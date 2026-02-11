from fastapi import APIRouter, HTTPException, status
from models.fraud_model import FraudDetectionModel
from core.database import get_collection
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/fraud", tags=["Fraud Detection"])

# Initialize model
fraud_model = FraudDetectionModel()
fraud_model.load_model()

class FraudPredictionRequest(BaseModel):
    tampering_score: float
    ocr_confidence: float
    invalid_fields_count: int
    mismatch_flags: int

@router.post("/predict/{document_id}")
async def predict_fraud(document_id: str):
    """Predict fraud probability for a document"""
    try:
        # Get document from MongoDB
        documents_collection = get_collection("documents")
        document = await documents_collection.find_one({"document_id": document_id})
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Extract features from document analysis
        forgery_analysis = document.get("forgery_analysis", {})
        extracted_info = document.get("extracted_info", {})
        
        # Calculate features
        tampering_score = forgery_analysis.get("confidence_score", 0.0)
        
        # OCR confidence (inverse of errors)
        parsed_data = extracted_info.get("parsed_data", {})
        invalid_fields = sum([
            1 for v in parsed_data.values() 
            if v is None or v == "" or v == "unknown"
        ])
        ocr_confidence = max(0.0, 1.0 - (invalid_fields * 0.15))
        
        # Count invalid fields
        invalid_fields_count = invalid_fields
        
        # Count mismatches (if validation exists)
        mismatch_flags = 0
        if "validation_result" in document:
            mismatch_flags = len(document["validation_result"].get("errors", []))
        
        # Prepare features
        features = {
            'tampering_score': tampering_score,
            'ocr_confidence': ocr_confidence,
            'invalid_fields_count': invalid_fields_count,
            'mismatch_flags': mismatch_flags
        }
        
        # Predict fraud
        prediction = fraud_model.predict_fraud(features)
        
        # Update document with fraud prediction
        await documents_collection.update_one(
            {"document_id": document_id},
            {"$set": {
                "fraud_prediction": prediction,
                "fraud_status": "completed"
            }}
        )
        
        return {
            "success": True,
            "document_id": document_id,
            "is_fraud": prediction["is_fraud"],
            "fraud_probability": prediction["fraud_probability"],
            "risk_level": prediction["risk_level"],
            "confidence": prediction["confidence"],
            "features": features
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Fraud prediction failed: {str(e)}"
        )

@router.post("/predict-custom")
async def predict_fraud_custom(request: FraudPredictionRequest):
    """Predict fraud with custom features"""
    try:
        features = {
            'tampering_score': request.tampering_score,
            'ocr_confidence': request.ocr_confidence,
            'invalid_fields_count': request.invalid_fields_count,
            'mismatch_flags': request.mismatch_flags
        }
        
        prediction = fraud_model.predict_fraud(features)
        
        return {
            "success": True,
            "is_fraud": prediction["is_fraud"],
            "fraud_probability": prediction["fraud_probability"],
            "risk_level": prediction["risk_level"],
            "confidence": prediction["confidence"]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Fraud prediction failed: {str(e)}"
        )

@router.get("/result/{document_id}")
async def get_fraud_result(document_id: str):
    """Get fraud prediction results"""
    documents_collection = get_collection("documents")
    document = await documents_collection.find_one({"document_id": document_id})
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if "fraud_prediction" not in document:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Fraud prediction not performed. Use /fraud/predict/{document_id} first"
        )
    
    return {
        "document_id": document_id,
        "fraud_prediction": document["fraud_prediction"],
        "fraud_status": document.get("fraud_status", "unknown")
    }

@router.post("/train")
async def train_model(n_samples: int = 2000):
    """Train/retrain the fraud detection model"""
    try:
        accuracy = fraud_model.train_model(n_samples)
        return {
            "success": True,
            "message": "Model trained successfully",
            "accuracy": accuracy,
            "samples": n_samples
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model training failed: {str(e)}"
        )
