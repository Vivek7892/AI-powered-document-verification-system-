from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from schemas.document import DocumentUploadResponse, DocumentType, DocumentStatus
from core.database import get_collection
from config import settings
import aiofiles
import os
from datetime import datetime
from bson import ObjectId

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    document_type: DocumentType = Form(...)
):
    # Validate file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.extensions_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {settings.ALLOWED_EXTENSIONS}"
        )
    
    # Validate file size
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE} bytes"
        )
    
    # Generate unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_filename = f"{document_type.value}_{timestamp}_{file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    # Save file
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(content)
    
    # Save metadata to MongoDB
    documents_collection = get_collection("documents")
    document_data = {
        "user_id": "temp_user",  # Replace with actual user_id from JWT
        "document_type": document_type.value,
        "file_name": file.filename,
        "file_path": file_path,
        "upload_date": datetime.utcnow(),
        "status": DocumentStatus.PENDING.value
    }
    
    result = await documents_collection.insert_one(document_data)
    
    return DocumentUploadResponse(
        id=str(result.inserted_id),
        document_type=document_type,
        file_name=file.filename,
        status=DocumentStatus.PENDING,
        upload_date=document_data["upload_date"],
        message="Document uploaded successfully"
    )

@router.get("/{document_id}")
async def get_document(document_id: str):
    try:
        documents_collection = get_collection("documents")
        document = await documents_collection.find_one({"_id": ObjectId(document_id)})
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        document["id"] = str(document.pop("_id"))
        return document
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid document ID: {str(e)}"
        )
