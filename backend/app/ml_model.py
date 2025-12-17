"""
Machine Learning Model for Phishing Detection
Supports training, evaluation, and inference
"""

import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, Optional, List
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
from xgboost import XGBClassifier
import warnings
warnings.filterwarnings('ignore')

from .feature_extractor import URLFeatureExtractor


class PhishingDetectionModel:
    """ML Model for detecting phishing websites"""
    
    def __init__(self, model_path: Optional[str] = None):
        self.feature_extractor = URLFeatureExtractor()
        self.scaler = StandardScaler()
        self.model = None
        self.feature_importances = None
        self.model_path = model_path or os.path.join(os.path.dirname(__file__), '..', 'models', 'phishing_model.joblib')
        
        # Try to load existing model
        if os.path.exists(self.model_path):
            self.load_model()
    
    def create_ensemble_model(self) -> VotingClassifier:
        """Create an ensemble model combining multiple classifiers"""
        rf = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        xgb = XGBClassifier(
            n_estimators=100,
            max_depth=10,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            use_label_encoder=False,
            eval_metric='logloss'
        )
        
        gb = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=10,
            learning_rate=0.1,
            random_state=42
        )
        
        ensemble = VotingClassifier(
            estimators=[('rf', rf), ('xgb', xgb), ('gb', gb)],
            voting='soft'
        )
        
        return ensemble
    
    def train(self, X: np.ndarray, y: np.ndarray, optimize: bool = False) -> Dict[str, Any]:
        """Train the model on provided data"""
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        if optimize:
            # Hyperparameter optimization for XGBoost
            param_grid = {
                'n_estimators': [100, 200],
                'max_depth': [5, 10, 15],
                'learning_rate': [0.05, 0.1, 0.2],
                'subsample': [0.8, 1.0]
            }
            
            xgb = XGBClassifier(random_state=42, use_label_encoder=False, eval_metric='logloss')
            grid_search = GridSearchCV(xgb, param_grid, cv=5, scoring='f1', n_jobs=-1)
            grid_search.fit(X_train_scaled, y_train)
            self.model = grid_search.best_estimator_
        else:
            self.model = self.create_ensemble_model()
            self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred),
            'recall': recall_score(y_test, y_pred),
            'f1_score': f1_score(y_test, y_pred),
            'roc_auc': roc_auc_score(y_test, y_pred_proba),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
        }
        
        # Cross-validation score
        cv_scores = cross_val_score(self.model, X_train_scaled, y_train, cv=5, scoring='f1')
        metrics['cv_f1_mean'] = cv_scores.mean()
        metrics['cv_f1_std'] = cv_scores.std()
        
        # Feature importances (from Random Forest component)
        if hasattr(self.model, 'estimators_'):
            rf_model = self.model.named_estimators_.get('rf')
            if rf_model and hasattr(rf_model, 'feature_importances_'):
                self.feature_importances = dict(zip(
                    self.feature_extractor.feature_names,
                    rf_model.feature_importances_
                ))
        elif hasattr(self.model, 'feature_importances_'):
            self.feature_importances = dict(zip(
                self.feature_extractor.feature_names,
                self.model.feature_importances_
            ))
        
        return metrics
    
    def predict(self, url: str) -> Dict[str, Any]:
        """Predict if a URL is phishing or legitimate"""
        if self.model is None:
            raise ValueError("Model not trained or loaded")
        
        # Extract features
        features = self.feature_extractor.extract_features(url)
        feature_vector = np.array([[features[name] for name in self.feature_extractor.feature_names]])
        
        # Scale features
        feature_vector_scaled = self.scaler.transform(feature_vector)
        
        # Predict
        prediction = self.model.predict(feature_vector_scaled)[0]
        probabilities = self.model.predict_proba(feature_vector_scaled)[0]
        
        # Get feature explanations
        explanations = self.feature_extractor.get_feature_importance_explanation(features)
        
        result = {
            'url': url,
            'prediction': 'phishing' if prediction == 1 else 'legitimate',
            'is_phishing': bool(prediction == 1),
            'confidence': float(max(probabilities)),
            'phishing_probability': float(probabilities[1]),
            'legitimate_probability': float(probabilities[0]),
            'features': features,
            'risk_factors': explanations,
            'feature_importances': self._get_top_features(features) if self.feature_importances else []
        }
        
        return result
    
    def predict_batch(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Predict for multiple URLs"""
        return [self.predict(url) for url in urls]
    
    def _get_top_features(self, features: Dict[str, Any], top_n: int = 5) -> List[Dict[str, Any]]:
        """Get top contributing features for a prediction"""
        if not self.feature_importances:
            return []
        
        # Calculate weighted feature contributions
        contributions = []
        for name, importance in self.feature_importances.items():
            contributions.append({
                'feature': name,
                'importance': importance,
                'value': features.get(name, 0)
            })
        
        # Sort by importance
        contributions.sort(key=lambda x: x['importance'], reverse=True)
        return contributions[:top_n]
    
    def save_model(self, path: Optional[str] = None):
        """Save model to disk"""
        save_path = path or self.model_path
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_importances': self.feature_importances,
            'feature_names': self.feature_extractor.feature_names
        }
        joblib.dump(model_data, save_path)
    
    def load_model(self, path: Optional[str] = None):
        """Load model from disk"""
        load_path = path or self.model_path
        if os.path.exists(load_path):
            model_data = joblib.load(load_path)
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_importances = model_data.get('feature_importances')
            return True
        return False


def generate_synthetic_dataset(n_samples: int = 5000) -> Tuple[np.ndarray, np.ndarray]:
    """Generate synthetic dataset for training when real data unavailable"""
    np.random.seed(42)
    extractor = URLFeatureExtractor()
    
    # Sample legitimate URLs patterns
    legitimate_domains = [
        'google.com', 'facebook.com', 'amazon.com', 'microsoft.com', 'apple.com',
        'github.com', 'stackoverflow.com', 'wikipedia.org', 'linkedin.com', 'twitter.com',
        'youtube.com', 'netflix.com', 'reddit.com', 'instagram.com', 'yahoo.com'
    ]
    
    # Sample phishing URL patterns
    phishing_patterns = [
        'secure-login-{}.tk', 'verify-account-{}.ml', 'update-password-{}.ga',
        '{}-security.cf', 'signin-{}.gq', 'account-verify-{}.xyz',
        '{}.login-secure.top', 'banking-{}.club', '{}-confirm.online'
    ]
    
    X = []
    y = []
    
    # Generate legitimate URLs
    for _ in range(n_samples // 2):
        domain = np.random.choice(legitimate_domains)
        paths = ['', '/home', '/about', '/products', '/contact', '/login', '/account']
        path = np.random.choice(paths)
        scheme = 'https' if np.random.random() > 0.1 else 'http'
        url = f"{scheme}://{domain}{path}"
        
        features = extractor.get_feature_vector(url)
        X.append(features)
        y.append(0)  # Legitimate
    
    # Generate phishing URLs
    for _ in range(n_samples // 2):
        pattern = np.random.choice(phishing_patterns)
        brand = np.random.choice(['google', 'facebook', 'amazon', 'paypal', 'apple', 'microsoft'])
        domain = pattern.format(brand)
        
        # Add random suspicious elements
        if np.random.random() > 0.5:
            domain = f"www.{domain}"
        if np.random.random() > 0.7:
            domain = f"secure.{domain}"
        
        paths = ['', '/login', '/verify', '/update', '/confirm', '/account/security']
        path = np.random.choice(paths)
        
        # Most phishing sites use http
        scheme = 'http' if np.random.random() > 0.3 else 'https'
        url = f"{scheme}://{domain}{path}"
        
        # Sometimes add suspicious query params
        if np.random.random() > 0.6:
            url += f"?user={np.random.randint(1000, 9999)}&token={np.random.randint(100000, 999999)}"
        
        features = extractor.get_feature_vector(url)
        X.append(features)
        y.append(1)  # Phishing
    
    return np.array(X), np.array(y)


def train_and_save_model():
    """Train model on synthetic data and save"""
    print("Generating synthetic dataset...")
    X, y = generate_synthetic_dataset(10000)
    
    print("Training model...")
    model = PhishingDetectionModel()
    metrics = model.train(X, y, optimize=False)
    
    print("\nTraining Results:")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall: {metrics['recall']:.4f}")
    print(f"F1 Score: {metrics['f1_score']:.4f}")
    print(f"ROC AUC: {metrics['roc_auc']:.4f}")
    print(f"CV F1 (mean±std): {metrics['cv_f1_mean']:.4f}±{metrics['cv_f1_std']:.4f}")
    
    print("\nSaving model...")
    model.save_model()
    print(f"Model saved to {model.model_path}")
    
    return model, metrics


if __name__ == "__main__":
    train_and_save_model()

