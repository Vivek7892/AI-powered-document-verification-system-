from fastapi import APIRouter, UploadFile, File, HTTPException, status
from core.database import get_collection
from config import settings
from services.s3_service import S3Service
import aiofiles
import os
from datetime import datetime
from bson import ObjectId
import uuid
import tempfile

router = APIRouter(tags=["Upload"])

s3_service = S3Service()

@router.post("/upload-document", status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)):
    # Validate file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.extensions_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed types: {', '.join(settings.extensions_list)}"
        )
    
    # Validate file size
    content = await file.read()
    file_size = len(content)
    
    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE / (1024*1024):.1f}MB"
        )
    
    # Generate unique document ID
    document_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # S3 object key (path in bucket)
    s3_key = f"documents/{document_id}/{timestamp}_{file.filename}"
    
    # Save to temporary local file for processing
    temp_dir = tempfile.gettempdir()
    local_temp_path = os.path.join(temp_dir, f"{document_id}_{file.filename}")
    
    async with aiofiles.open(local_temp_path, 'wb') as f:
        await f.write(content)
    
    # Upload to S3
    s3_url = s3_service.upload_file(local_temp_path, s3_key)
    
    if not s3_url:
        # Cleanup and raise error
        os.remove(local_temp_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload to S3"
        )
    
    # Store metadata in MongoDB
    documents_collection = get_collection("documents")
    document_data = {
        "document_id": document_id,
        "original_filename": file.filename,
        "s3_key": s3_key,
        "s3_url": s3_url,
        "local_temp_path": local_temp_path,  # For analysis
        "file_size": file_size,
        "file_type": file_ext,
        "upload_date": datetime.utcnow(),
        "status": "uploaded",
        "storage": "s3"
    }
    
    await documents_collection.insert_one(document_data)
    
    # Return JSON response
    return {
        "success": True,
        "message": "Document uploaded to AWS S3 successfully",
        "document_id": document_id,
        "filename": file.filename,
        "file_size": file_size,
        "file_type": file_ext,
        "s3_url": s3_url,
        "upload_date": document_data["upload_date"].isoformat()
    }

@router.get("/download/{document_id}")
async def download_document(document_id: str):
    """Generate presigned URL for document download"""
    documents_collection = get_collection("documents")
    document = await documents_collection.find_one({"document_id": document_id})
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Generate presigned URL (valid for 1 hour)
    presigned_url = s3_service.generate_presigned_url(document["s3_key"], expiration=3600)
    
    if not presigned_url:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate download URL"
        )
    
    return {
        "document_id": document_id,
        "filename": document["original_filename"],
        "download_url": presigned_url,
        "expires_in": 3600
    }

@router.delete("/delete/{document_id}")
async def delete_document(document_id: str):
    """Delete document from S3 and MongoDB"""
    documents_collection = get_collection("documents")
    document = await documents_collection.find_one({"document_id": document_id})
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Delete from S3
    s3_deleted = s3_service.delete_file(document["s3_key"])
    
    # Delete local temp file if exists
    if "local_temp_path" in document and os.path.exists(document["local_temp_path"]):
        try:
            os.remove(document["local_temp_path"])
        except:
            pass
    
    # Delete from MongoDB
    await documents_collection.delete_one({"document_id": document_id})
    
    return {
        "success": True,
        "message": "Document deleted successfully",
        "document_id": document_id,
        "s3_deleted": s3_deleted
    }
