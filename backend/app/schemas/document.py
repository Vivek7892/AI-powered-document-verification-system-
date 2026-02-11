from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class DocumentType(str, Enum):
    AADHAAR = "aadhaar"
    MARKS_CARD = "marks_card"
    CASTE_CERTIFICATE = "caste_certificate"
    INCOME_CERTIFICATE = "income_certificate"

class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class DocumentUploadResponse(BaseModel):
    id: str
    document_type: DocumentType
    file_name: str
    status: DocumentStatus
    upload_date: datetime
    message: str

class DocumentResponse(BaseModel):
    id: str
    user_id: str
    document_type: DocumentType
    file_name: str
    file_path: str
    status: DocumentStatus
    upload_date: datetime
