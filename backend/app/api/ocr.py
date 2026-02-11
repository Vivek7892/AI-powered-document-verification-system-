from fastapi import APIRouter, HTTPException, status
from services.ocr_service import OCRService
from core.database import get_collection
from bson import ObjectId

router = APIRouter(prefix="/ocr", tags=["OCR"])

@router.post("/extract/{document_id}")
async def extract_document_text(document_id: str):
    """Extract text and information from uploaded document (uses local temp file)"""
    try:
        # Get document from MongoDB
        documents_collection = get_collection("documents")
        document = await documents_collection.find_one({"document_id": document_id})
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Use local temp file for analysis
        file_path = document.get("local_temp_path")
        
        if not file_path:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Local file not available for analysis"
            )
        
        # Extract information using OCR
        extracted_info = OCRService.extract_document_info(file_path)
        
        # Update document with extracted info
        await documents_collection.update_one(
            {"document_id": document_id},
            {"$set": {
                "extracted_info": extracted_info,
                "ocr_status": "completed"
            }}
        )
        
        return {
            "success": True,
            "document_id": document_id,
            "extracted_info": {
                "name": extracted_info["name"],
                "date_of_birth": extracted_info["date_of_birth"],
                "document_number": extracted_info["document_number"],
                "address": extracted_info["address"]
            },
            "raw_text_length": len(extracted_info["raw_text"]),
            "storage": "Analysis performed on local temp file, results stored in MongoDB"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OCR extraction failed: {str(e)}"
        )

@router.get("/result/{document_id}")
async def get_extraction_result(document_id: str):
    """Get previously extracted document information"""
    documents_collection = get_collection("documents")
    document = await documents_collection.find_one({"document_id": document_id})
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if "extracted_info" not in document:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document has not been processed yet. Use /ocr/extract/{document_id} first"
        )
    
    return {
        "document_id": document_id,
        "extracted_info": document["extracted_info"],
        "ocr_status": document.get("ocr_status", "unknown"),
        "storage_info": {
            "s3_url": document.get("s3_url"),
            "s3_key": document.get("s3_key")
        }
    }
