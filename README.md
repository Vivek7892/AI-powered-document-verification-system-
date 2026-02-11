# AI-Powered Document Verification System

Full-stack application for document verification using OCR, forgery detection, and fraud analysis with AI/ML capabilities.

## Tech Stack

**Backend:** FastAPI, MongoDB, AWS S3, LangChain, Tesseract OCR, OpenCV  
**Frontend:** React, Vite, TailwindCSS, Chart.js  
**ML/AI:** scikit-learn, FAISS, sentence-transformers

## Prerequisites

- Python 3.8+
- Node.js 16+
- MongoDB Atlas account
- AWS account (S3)
- Tesseract OCR installed

## Quick Start

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your credentials
python init_mongodb.py
python train_fraud_model.py
python -m uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`

## Configuration

Edit `backend/.env`:
- AWS credentials and S3 bucket
- MongoDB connection string
- JWT secret key
- CORS allowed origins

## Features

- Document upload (PDF, JPG, PNG)
- OCR text extraction
- Forgery detection
- Fraud analysis with ML
- Document management dashboard

## API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.

## Project Structure

```
PROJECT_/
├── backend/          # FastAPI application
│   ├── app/
│   │   ├── api/      # API routes
│   │   ├── core/     # Database & config
│   │   ├── models/   # Data models
│   │   ├── schemas/  # Pydantic schemas
│   │   └── services/ # Business logic
│   └── requirements.txt
└── frontend/         # React application
    ├── src/
    │   ├── components/
    │   ├── pages/
    │   └── services/
    └── package.json
```

## License

MIT
