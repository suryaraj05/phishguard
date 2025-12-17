"""
Firebase Firestore Database Integration
"""

import os
from datetime import datetime
from typing import Dict, Any, List, Optional
import firebase_admin
from firebase_admin import credentials, firestore
from .config import settings


class FirebaseDB:
    """Firebase Firestore database wrapper"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not FirebaseDB._initialized:
            self._init_firebase()
            FirebaseDB._initialized = True
    
    def _init_firebase(self):
        """Initialize Firebase Admin SDK"""
        try:
            if settings.FIREBASE_CREDENTIALS_PATH and os.path.exists(settings.FIREBASE_CREDENTIALS_PATH):
                cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
                firebase_admin.initialize_app(cred)
            else:
                # Use default credentials or mock for development
                try:
                    firebase_admin.initialize_app()
                except ValueError:
                    pass  # Already initialized
            
            self.db = firestore.client()
            self.users_collection = self.db.collection('users')
            self.urls_collection = self.db.collection('analyzed_urls')
            self.feedback_collection = self.db.collection('feedback')
        except Exception as e:
            print(f"Firebase initialization error: {e}")
            self.db = None
    
    @property
    def is_connected(self) -> bool:
        return self.db is not None


class MockDB:
    """Mock database for development without Firebase"""
    
    def __init__(self):
        self.users: Dict[str, Dict] = {}
        self.urls: Dict[str, Dict] = {}
        self.feedback: Dict[str, Dict] = {}
        self._url_counter = 0
        self._feedback_counter = 0
    
    @property
    def is_connected(self) -> bool:
        return True


# Database instance
_db_instance = None


def get_db():
    """Get database instance (Firebase or Mock)"""
    global _db_instance
    if _db_instance is None:
        # Try Firebase first, fall back to mock
        try:
            _db_instance = FirebaseDB()
            if _db_instance.is_connected:
                print("Connected to Firebase Firestore")
            else:
                print("Using mock database for development")
                _db_instance = MockDB()
        except Exception as e:
            print(f"Firebase error: {e}")
            print("Using mock database for development")
            _db_instance = MockDB()
    return _db_instance


# User operations
async def create_user(user_id: str, email: str, hashed_password: str, name: str = "") -> Dict[str, Any]:
    """Create a new user"""
    db = get_db()
    user_data = {
        'id': user_id,
        'email': email,
        'hashed_password': hashed_password,
        'name': name,
        'created_at': datetime.utcnow().isoformat(),
        'updated_at': datetime.utcnow().isoformat(),
        'is_active': True,
        'urls_analyzed': 0
    }
    
    if isinstance(db, FirebaseDB) and db.is_connected:
        db.users_collection.document(user_id).set(user_data)
    else:
        db.users[user_id] = user_data
    
    return user_data


async def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Get user by email"""
    db = get_db()
    
    if isinstance(db, FirebaseDB) and db.is_connected:
        users = db.users_collection.where('email', '==', email).limit(1).stream()
        for user in users:
            return user.to_dict()
        return None
    else:
        for user in db.users.values():
            if user.get('email') == email:
                return user
        return None


async def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    """Get user by ID"""
    db = get_db()
    
    if isinstance(db, FirebaseDB) and db.is_connected:
        doc = db.users_collection.document(user_id).get()
        if doc.exists:
            return doc.to_dict()
        return None
    else:
        return db.users.get(user_id)


async def update_user(user_id: str, data: Dict[str, Any]) -> bool:
    """Update user data"""
    db = get_db()
    data['updated_at'] = datetime.utcnow().isoformat()
    
    if isinstance(db, FirebaseDB) and db.is_connected:
        db.users_collection.document(user_id).update(data)
    else:
        if user_id in db.users:
            db.users[user_id].update(data)
    return True


# URL analysis operations
async def save_url_analysis(user_id: str, url: str, result: Dict[str, Any]) -> str:
    """Save URL analysis result"""
    db = get_db()
    
    analysis_data = {
        'user_id': user_id,
        'url': url,
        'prediction': result.get('prediction'),
        'is_phishing': result.get('is_phishing'),
        'confidence': result.get('confidence'),
        'phishing_probability': result.get('phishing_probability'),
        'risk_factors': result.get('risk_factors', []),
        'analyzed_at': datetime.utcnow().isoformat()
    }
    
    if isinstance(db, FirebaseDB) and db.is_connected:
        doc_ref = db.urls_collection.add(analysis_data)
        return doc_ref[1].id
    else:
        db._url_counter += 1
        doc_id = f"url_{db._url_counter}"
        analysis_data['id'] = doc_id
        db.urls[doc_id] = analysis_data
        return doc_id


async def get_user_url_history(user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Get user's URL analysis history"""
    db = get_db()
    
    if isinstance(db, FirebaseDB) and db.is_connected:
        # Simple query without ordering to avoid composite index requirement
        docs = db.urls_collection.where('user_id', '==', user_id).limit(limit).stream()
        results = [doc.to_dict() for doc in docs]
        # Sort in Python instead
        results.sort(key=lambda x: x.get('analyzed_at', ''), reverse=True)
        return results
    else:
        user_urls = [u for u in db.urls.values() if u.get('user_id') == user_id]
        user_urls.sort(key=lambda x: x.get('analyzed_at', ''), reverse=True)
        return user_urls[:limit]


async def get_analytics(user_id: Optional[str] = None) -> Dict[str, Any]:
    """Get analytics data"""
    db = get_db()
    
    if isinstance(db, FirebaseDB) and db.is_connected:
        query = db.urls_collection
        if user_id:
            query = query.where('user_id', '==', user_id)
        
        docs = list(query.stream())
        total = len(docs)
        phishing = sum(1 for d in docs if d.to_dict().get('is_phishing'))
        legitimate = total - phishing
    else:
        if user_id:
            urls = [u for u in db.urls.values() if u.get('user_id') == user_id]
        else:
            urls = list(db.urls.values())
        
        total = len(urls)
        phishing = sum(1 for u in urls if u.get('is_phishing'))
        legitimate = total - phishing
    
    return {
        'total_analyzed': total,
        'phishing_detected': phishing,
        'legitimate_detected': legitimate,
        'phishing_rate': phishing / total if total > 0 else 0
    }


# Feedback operations
async def save_feedback(user_id: str, url: str, is_correct: bool, actual_label: str, comments: str = "") -> str:
    """Save user feedback on prediction"""
    db = get_db()
    
    feedback_data = {
        'user_id': user_id,
        'url': url,
        'is_correct': is_correct,
        'actual_label': actual_label,
        'comments': comments,
        'submitted_at': datetime.utcnow().isoformat()
    }
    
    if isinstance(db, FirebaseDB) and db.is_connected:
        doc_ref = db.feedback_collection.add(feedback_data)
        return doc_ref[1].id
    else:
        db._feedback_counter += 1
        doc_id = f"feedback_{db._feedback_counter}"
        feedback_data['id'] = doc_id
        db.feedback[doc_id] = feedback_data
        return doc_id

