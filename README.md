# PhishGuard - ML-Based Phishing Website Detection System

A comprehensive machine learning system that detects and classifies websites as legitimate or phishing based on URL features and security criteria.

![PhishGuard](https://img.shields.io/badge/ML-Phishing%20Detection-00d4aa)
![Python](https://img.shields.io/badge/Python-3.9+-blue)
![React](https://img.shields.io/badge/React-18-61dafb)

## Features

### Core Features
- 🔍 **Real-time URL Analysis** - Instant classification of URLs as legitimate or phishing
- 🧠 **ML-Powered Detection** - Ensemble model (Random Forest + XGBoost + Gradient Boosting)
- 📊 **30+ URL Features** - Comprehensive feature extraction including length, domain patterns, security indicators
- 🔐 **User Authentication** - Secure login/registration system
- 📈 **Analytics Dashboard** - Visualize detection statistics and model performance

### Additional Features
- ✅ Confidence scores for predictions
- 📋 URL analysis history for authenticated users
- 📦 Batch URL analysis capability
- 📄 Export reports in CSV format
- 🎯 Feature importance visualization
- 🔔 Risk factor explanations

## Tech Stack

### Backend
- **Framework**: FastAPI
- **ML Libraries**: scikit-learn, XGBoost, pandas, numpy
- **Database**: Firebase Firestore (with mock DB for development)
- **Authentication**: JWT with bcrypt password hashing

### Frontend
- **Framework**: React 18 with Vite
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Animations**: Framer Motion
- **Icons**: Lucide React

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration settings
│   │   ├── auth.py              # Authentication logic
│   │   ├── database.py          # Firebase/Mock database
│   │   ├── feature_extractor.py # URL feature extraction
│   │   └── ml_model.py          # ML model training & inference
│   ├── models/                  # Saved model files
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── context/             # Auth context
│   │   ├── pages/               # Page components
│   │   ├── api.js               # API client
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. (Optional) Configure Firebase:
   - Create a Firebase project
   - Download service account credentials
   - Set `FIREBASE_CREDENTIALS_PATH` in `.env`

5. Train the ML model (first run only):
```bash
python -m app.ml_model
```

6. Start the server:
```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

4. Open http://localhost:3000 in your browser

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `GET /api/v1/auth/me` - Get current user

### URL Analysis
- `POST /api/v1/analyze` - Analyze single URL
- `POST /api/v1/analyze/batch` - Analyze multiple URLs (auth required)

### History & Analytics
- `GET /api/v1/history` - Get analysis history (auth required)
- `GET /api/v1/analytics` - Get user analytics (auth required)
- `GET /api/v1/analytics/global` - Get global analytics

### Export
- `GET /api/v1/export/csv` - Export history as CSV (auth required)

### Model Info
- `GET /api/v1/model/info` - Get model information

## URL Features Extracted

The system extracts 30+ features from URLs:

| Category | Features |
|----------|----------|
| Length | URL length, domain length, path length, query length |
| Counts | Dots, hyphens, underscores, slashes, digits, special chars |
| Security | HTTPS, IP address, @ symbol, suspicious TLD |
| Domain | Subdomains, digits in domain, suspicious keywords |
| Entropy | URL entropy, domain entropy |
| Ratios | Digit ratio, letter ratio, special char ratio |

## ML Model

The system uses an ensemble voting classifier combining:
- **Random Forest** - 100 estimators, max depth 15
- **XGBoost** - 100 estimators, learning rate 0.1
- **Gradient Boosting** - 100 estimators, max depth 10

### Performance Metrics
- Accuracy: ~95%+
- Precision: ~95%+
- Recall: ~95%+
- F1 Score: ~95%+
- ROC AUC: ~98%+

## Environment Variables

Create a `.env` file in the backend directory:

```env
SECRET_KEY=your-super-secret-key
DEBUG=false
FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json
FIREBASE_PROJECT_ID=your-project-id
```

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

