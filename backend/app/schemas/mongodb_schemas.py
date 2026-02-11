from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

# Enums
class DocumentType(str, Enum):
    AADHAAR = "aadhaar"
    MARKS_CARD = "marks_card"
    CASTE_CERTIFICATE = "caste_certificate"
    INCOME_CERTIFICATE = "income_certificate"

class VerificationStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    VERIFIED = "verified"
    REJECTED = "rejected"
    FAILED = "failed"

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

# User Schema
class UserSchema(BaseModel):
    email: EmailStr
    password_hash: str
    full_name: str
    phone: Optional[str] = None
    role: str = "user"  # user, admin, verifier
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None

# Document Schema
class DocumentSchema(BaseModel):
    document_id: str
    user_id: str
    document_type: DocumentType
    original_filename: str
    stored_filename: str
    file_path: str
    file_size: int
    file_type: str
    upload_date: datetime = Field(default_factory=datetime.utcnow)
    status: VerificationStatus = VerificationStatus.PENDING
    
    # OCR Results
    extracted_info: Optional[Dict[str, Any]] = None
    ocr_status: Optional[str] = None
    ocr_confidence: Optional[float] = None
    
    # Forgery Detection
    forgery_analysis: Optional[Dict[str, Any]] = None
    forgery_status: Optional[str] = None
    tampering_detected: Optional[bool] = None
    tampering_score: Optional[float] = None
    
    # Fraud Prediction
    fraud_prediction: Optional[Dict[str, Any]] = None
    fraud_status: Optional[str] = None
    fraud_probability: Optional[float] = None
    risk_level: Optional[RiskLevel] = None
    
    # Validation
    validation_result: Optional[Dict[str, Any]] = None
    validation_errors: Optional[List[str]] = None
    
    # Metadata
    processed_at: Optional[datetime] = None
    verified_by: Optional[str] = None
    notes: Optional[str] = None

# Verification Result Schema
class VerificationResultSchema(BaseModel):
    verification_id: str
    document_id: str
    user_id: str
    document_type: DocumentType
    
    # Overall Status
    status: VerificationStatus
    final_decision: str  # approved, rejected, needs_review
    
    # Scores
    overall_confidence: float
    fraud_probability: float
    tampering_score: float
    ocr_confidence: float
    
    # Risk Assessment
    risk_level: RiskLevel
    risk_factors: List[str] = []
    
    # Detailed Results
    ocr_results: Dict[str, Any]
    forgery_results: Dict[str, Any]
    fraud_results: Dict[str, Any]
    validation_results: Dict[str, Any]
    
    # Extracted Data
    extracted_fields: Dict[str, Any]
    invalid_fields: List[str] = []
    missing_fields: List[str] = []
    
    # Verification Details
    verification_timestamp: datetime = Field(default_factory=datetime.utcnow)
    processing_time_seconds: Optional[float] = None
    verified_by: Optional[str] = None
    reviewer_notes: Optional[str] = None
    
    # Audit Trail
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Response Models
class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime

class DocumentResponse(BaseModel):
    id: str
    document_id: str
    document_type: DocumentType
    original_filename: str
    upload_date: datetime
    status: VerificationStatus
    fraud_probability: Optional[float] = None
    risk_level: Optional[RiskLevel] = None

class VerificationResponse(BaseModel):
    verification_id: str
    document_id: str
    status: VerificationStatus
    final_decision: str
    fraud_probability: float
    risk_level: RiskLevel
    verification_timestamp: datetime
