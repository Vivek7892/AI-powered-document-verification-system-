from fastapi import APIRouter, HTTPException, status
from services.forgery_detection import ForgeryDetection
from core.database import get_collection

router = APIRouter(prefix="/forgery", tags=["Forgery Detection"])

@router.post("/detect/{document_id}")
async def detect_forgery(document_id: str):
    """Detect document tampering and forgery (uses local temp file)"""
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
        
        # Run forgery detection
        analysis_result = ForgeryDetection.analyze_document(file_path)
        
        # Update document with forgery analysis
        await documents_collection.update_one(
            {"document_id": document_id},
            {"$set": {
                "forgery_analysis": analysis_result,
                "forgery_status": "completed"
            }}
        )
        
        return {
            "success": True,
            "document_id": document_id,
            "tampered": analysis_result["tampered"],
            "confidence_score": analysis_result["confidence_score"],
            "risk_level": analysis_result["risk_level"],
            "analysis": analysis_result["analysis"],
            "details": analysis_result["details"],
            "storage": "Analysis performed on local temp file, results stored in MongoDB"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Forgery detection failed: {str(e)}"
        )

@router.get("/result/{document_id}")
async def get_forgery_result(document_id: str):
    """Get forgery detection results"""
    documents_collection = get_collection("documents")
    document = await documents_collection.find_one({"document_id": document_id})
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if "forgery_analysis" not in document:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Forgery analysis not performed. Use /forgery/detect/{document_id} first"
        )
    
    return {
        "document_id": document_id,
        "forgery_analysis": document["forgery_analysis"],
        "forgery_status": document.get("forgery_status", "unknown"),
        "storage_info": {
            "s3_url": document.get("s3_url"),
            "s3_key": document.get("s3_key")
        }
    }
