"""
FastAPI Main Application
Phishing Detection API
"""

import os
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
import csv
import io
from fastapi.responses import StreamingResponse

from .config import settings
from .ml_model import PhishingDetectionModel, train_and_save_model
from .auth import (
    UserCreate, UserLogin, Token, UserResponse,
    register_user, login_user, get_current_user, get_current_user_optional
)
from . import database


# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="ML-powered phishing website detection and classification system",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML model
model = None


def get_model() -> PhishingDetectionModel:
    """Get or initialize the ML model"""
    global model
    if model is None:
        model = PhishingDetectionModel()
        if model.model is None:
            print("Training new model...")
            train_and_save_model()
            model = PhishingDetectionModel()
    return model


# Request/Response models
class URLAnalysisRequest(BaseModel):
    url: str


class BatchURLRequest(BaseModel):
    urls: List[str]


class FeedbackRequest(BaseModel):
    url: str
    is_correct: bool
    actual_label: str  # 'phishing' or 'legitimate'
    comments: Optional[str] = ""


class RiskFactor(BaseModel):
    feature: str
    risk: str
    description: str


class FeatureImportance(BaseModel):
    feature: str
    importance: float
    value: float


class URLAnalysisResponse(BaseModel):
    url: str
    prediction: str
    is_phishing: bool
    confidence: float
    phishing_probability: float
    legitimate_probability: float
    risk_factors: List[RiskFactor]
    feature_importances: List[FeatureImportance]
    analyzed_at: str


class AnalyticsResponse(BaseModel):
    total_analyzed: int
    phishing_detected: int
    legitimate_detected: int
    phishing_rate: float


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


# Authentication endpoints
@app.post(f"{settings.API_PREFIX}/auth/register", response_model=Token, tags=["Authentication"])
async def register(user_data: UserCreate):
    """Register a new user"""
    return await register_user(user_data)


@app.post(f"{settings.API_PREFIX}/auth/login", response_model=Token, tags=["Authentication"])
async def login(login_data: UserLogin):
    """Login with email and password"""
    return await login_user(login_data)


@app.get(f"{settings.API_PREFIX}/auth/me", response_model=UserResponse, tags=["Authentication"])
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""
    return UserResponse(
        id=current_user['id'],
        email=current_user['email'],
        name=current_user.get('name', ''),
        created_at=current_user['created_at'],
        urls_analyzed=current_user.get('urls_analyzed', 0)
    )


# URL Analysis endpoints
@app.post(f"{settings.API_PREFIX}/analyze", response_model=URLAnalysisResponse, tags=["URL Analysis"])
async def analyze_url(
    request: URLAnalysisRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Analyze a URL for phishing detection"""
    try:
        ml_model = get_model()
        result = ml_model.predict(request.url)
        
        # Save to history if user is authenticated
        if current_user:
            await database.save_url_analysis(current_user['id'], request.url, result)
            await database.update_user(
                current_user['id'],
                {'urls_analyzed': current_user.get('urls_analyzed', 0) + 1}
            )
        
        return URLAnalysisResponse(
            url=result['url'],
            prediction=result['prediction'],
            is_phishing=result['is_phishing'],
            confidence=result['confidence'],
            phishing_probability=result['phishing_probability'],
            legitimate_probability=result['legitimate_probability'],
            risk_factors=[RiskFactor(**rf) for rf in result['risk_factors']],
            feature_importances=[FeatureImportance(**fi) for fi in result['feature_importances']],
            analyzed_at=datetime.utcnow().isoformat()
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing URL: {str(e)}"
        )


@app.post(f"{settings.API_PREFIX}/analyze/batch", tags=["URL Analysis"])
async def analyze_urls_batch(
    request: BatchURLRequest,
    current_user: dict = Depends(get_current_user)
):
    """Analyze multiple URLs at once (requires authentication)"""
    if len(request.urls) > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 100 URLs per batch"
        )
    
    ml_model = get_model()
    results = []
    
    for url in request.urls:
        try:
            result = ml_model.predict(url)
            await database.save_url_analysis(current_user['id'], url, result)
            results.append({
                'url': url,
                'prediction': result['prediction'],
                'is_phishing': result['is_phishing'],
                'confidence': result['confidence'],
                'status': 'success'
            })
        except Exception as e:
            results.append({
                'url': url,
                'status': 'error',
                'error': str(e)
            })
    
    # Update user stats
    successful = sum(1 for r in results if r['status'] == 'success')
    await database.update_user(
        current_user['id'],
        {'urls_analyzed': current_user.get('urls_analyzed', 0) + successful}
    )
    
    return {
        'total': len(request.urls),
        'successful': successful,
        'failed': len(request.urls) - successful,
        'results': results
    }


# History endpoints
@app.get(f"{settings.API_PREFIX}/history", tags=["History"])
async def get_history(
    limit: int = Query(default=50, le=100),
    current_user: dict = Depends(get_current_user)
):
    """Get user's URL analysis history"""
    history = await database.get_user_url_history(current_user['id'], limit)
    return {'history': history, 'count': len(history)}


# Analytics endpoints
@app.get(f"{settings.API_PREFIX}/analytics", response_model=AnalyticsResponse, tags=["Analytics"])
async def get_user_analytics(current_user: dict = Depends(get_current_user)):
    """Get analytics for the current user"""
    return await database.get_analytics(current_user['id'])


@app.get(f"{settings.API_PREFIX}/analytics/global", response_model=AnalyticsResponse, tags=["Analytics"])
async def get_global_analytics():
    """Get global analytics (public)"""
    return await database.get_analytics()


# Feedback endpoints
@app.post(f"{settings.API_PREFIX}/feedback", tags=["Feedback"])
async def submit_feedback(
    feedback: FeedbackRequest,
    current_user: dict = Depends(get_current_user)
):
    """Submit feedback on a prediction"""
    feedback_id = await database.save_feedback(
        user_id=current_user['id'],
        url=feedback.url,
        is_correct=feedback.is_correct,
        actual_label=feedback.actual_label,
        comments=feedback.comments
    )
    return {'message': 'Feedback submitted successfully', 'feedback_id': feedback_id}


# Export endpoints
@app.get(f"{settings.API_PREFIX}/export/csv", tags=["Export"])
async def export_history_csv(current_user: dict = Depends(get_current_user)):
    """Export analysis history as CSV"""
    history = await database.get_user_url_history(current_user['id'], limit=1000)
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['URL', 'Prediction', 'Confidence', 'Phishing Probability', 'Analyzed At'])
    
    for item in history:
        writer.writerow([
            item.get('url', ''),
            item.get('prediction', ''),
            item.get('confidence', ''),
            item.get('phishing_probability', ''),
            item.get('analyzed_at', '')
        ])
    
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=phishing_analysis_history.csv"}
    )


# Model info endpoint
@app.get(f"{settings.API_PREFIX}/model/info", tags=["Model"])
async def get_model_info():
    """Get information about the ML model"""
    ml_model = get_model()
    return {
        'model_type': 'Ensemble (Random Forest + XGBoost + Gradient Boosting)',
        'feature_count': len(ml_model.feature_extractor.feature_names),
        'features': ml_model.feature_extractor.feature_names,
        'feature_importances': ml_model.feature_importances
    }


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize model on startup"""
    print("Initializing ML model...")
    get_model()
    print("Model ready!")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

