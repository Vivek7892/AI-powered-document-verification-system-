# AWS S3 Integration Guide

## Architecture

```
┌─────────────┐         ┌──────────────────┐         ┌─────────────┐
│   React     │────────▶│   FastAPI        │────────▶│  MongoDB    │
│   Frontend  │         │   Backend        │         │  (Metadata) │
└─────────────┘         └──────────────────┘         └─────────────┘
                               │
                               ├──▶ AWS S3 (Document Storage)
                               ├──▶ Local Temp (Analysis)
                               ├──▶ OCR API
                               ├──▶ Forgery API
                               └──▶ Fraud API
```

## Setup AWS S3

### 1. Create S3 Bucket

```bash
# Using AWS CLI
aws s3 mb s3://document-verification-bucket --region us-east-1

# Or use AWS Console:
# 1. Go to S3 Console
# 2. Click "Create bucket"
# 3. Name: document-verification-bucket
# 4. Region: us-east-1
# 5. Block all public access: Yes
# 6. Create bucket
```

### 2. Create IAM User

```bash
# 1. Go to IAM Console
# 2. Create new user: document-verification-user
# 3. Attach policy: AmazonS3FullAccess (or custom policy below)
# 4. Create access key
# 5. Save Access Key ID and Secret Access Key
```

### 3. Custom IAM Policy (Recommended)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:DeleteObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::document-verification-bucket",
        "arn:aws:s3:::document-verification-bucket/*"
      ]
    }
  ]
}
```

### 4. Configure Backend

Update `.env` file:

```env
# AWS S3 Configuration
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=us-east-1
AWS_S3_BUCKET_NAME=document-verification-bucket
```

### 5. Install Dependencies

```bash
cd backend
python -m pip install boto3
```

## How It Works

### Upload Flow

```
1. User uploads document
   ↓
2. FastAPI receives file
   ↓
3. Save to local temp file
   ↓
4. Upload to S3 (permanent storage)
   ↓
5. Store metadata in MongoDB
   - document_id
   - s3_key
   - s3_url
   - local_temp_path (for analysis)
   ↓
6. Return success response
```

### Analysis Flow

```
1. User requests analysis (OCR/Forgery/Fraud)
   ↓
2. API fetches document metadata from MongoDB
   ↓
3. Uses local_temp_path for analysis
   ↓
4. Runs analysis (OCR, OpenCV, ML)
   ↓
5. Stores results in MongoDB
   ↓
6. Returns analysis results
```

### Download Flow

```
1. User requests document download
   ↓
2. API generates presigned URL from S3
   ↓
3. Returns temporary download link (valid 1 hour)
   ↓
4. User downloads directly from S3
```

## API Endpoints

### Upload Document
```
POST /upload-document
- Uploads to S3
- Saves temp file locally
- Stores metadata in MongoDB
```

### Download Document
```
GET /download/{document_id}
- Generates presigned S3 URL
- Valid for 1 hour
```

### Delete Document
```
DELETE /delete/{document_id}
- Deletes from S3
- Deletes local temp file
- Removes from MongoDB
```

### Analysis Endpoints (Use Local Temp File)
```
POST /api/ocr/extract/{document_id}
POST /api/forgery/detect/{document_id}
POST /api/fraud/predict/{document_id}
```

## Benefits

### ✅ Scalability
- S3 handles unlimited storage
- No local disk space issues
- Automatic backups and versioning

### ✅ Security
- IAM-based access control
- Presigned URLs for temporary access
- Encrypted at rest

### ✅ Cost-Effective
- Pay only for storage used
- No server storage costs
- S3 Standard: $0.023/GB/month

### ✅ Performance
- Fast uploads/downloads
- CDN integration possible
- Global availability

### ✅ Separation of Concerns
- Storage: AWS S3
- Analysis: Local processing
- Metadata: MongoDB

## MongoDB Schema

```json
{
  "document_id": "uuid",
  "original_filename": "aadhaar.pdf",
  "s3_key": "documents/uuid/timestamp_aadhaar.pdf",
  "s3_url": "https://bucket.s3.amazonaws.com/...",
  "local_temp_path": "/tmp/uuid_aadhaar.pdf",
  "file_size": 245678,
  "file_type": ".pdf",
  "upload_date": "2024-01-20T10:30:00Z",
  "status": "uploaded",
  "storage": "s3",
  "extracted_info": {...},
  "forgery_analysis": {...},
  "fraud_prediction": {...}
}
```

## S3 Bucket Structure

```
document-verification-bucket/
├── documents/
│   ├── {document_id_1}/
│   │   └── {timestamp}_{filename}
│   ├── {document_id_2}/
│   │   └── {timestamp}_{filename}
│   └── ...
```

## Testing

### 1. Upload Document
```bash
curl -X POST "http://localhost:8000/upload-document" \
  -F "file=@test.pdf"
```

Response:
```json
{
  "success": true,
  "document_id": "uuid",
  "s3_url": "https://bucket.s3.amazonaws.com/documents/uuid/...",
  "message": "Document uploaded to AWS S3 successfully"
}
```

### 2. Download Document
```bash
curl "http://localhost:8000/download/uuid"
```

Response:
```json
{
  "document_id": "uuid",
  "download_url": "https://bucket.s3.amazonaws.com/...?presigned",
  "expires_in": 3600
}
```

### 3. Run Analysis
```bash
# OCR
curl -X POST "http://localhost:8000/api/ocr/extract/uuid"

# Forgery
curl -X POST "http://localhost:8000/api/forgery/detect/uuid"

# Fraud
curl -X POST "http://localhost:8000/api/fraud/predict/uuid"
```

## Cleanup

### Delete Temp Files (Optional)

Add cleanup job:

```python
import os
import time
from datetime import datetime, timedelta

def cleanup_temp_files(max_age_hours=24):
    """Delete temp files older than max_age_hours"""
    temp_dir = tempfile.gettempdir()
    cutoff_time = time.time() - (max_age_hours * 3600)
    
    for filename in os.listdir(temp_dir):
        if filename.startswith('document_'):
            filepath = os.path.join(temp_dir, filename)
            if os.path.getmtime(filepath) < cutoff_time:
                os.remove(filepath)
```

## Cost Estimation

### S3 Storage
- 1000 documents × 2MB = 2GB
- Cost: 2GB × $0.023 = $0.046/month

### S3 Requests
- 1000 uploads (PUT) = $0.005
- 1000 downloads (GET) = $0.0004
- Total: ~$0.01/month

### Total: ~$0.06/month for 1000 documents

## Security Best Practices

1. ✅ Use IAM roles (not root credentials)
2. ✅ Enable S3 bucket encryption
3. ✅ Block public access
4. ✅ Use presigned URLs for downloads
5. ✅ Rotate access keys regularly
6. ✅ Enable CloudTrail logging
7. ✅ Set bucket lifecycle policies

## Production Deployment

### Environment Variables

```env
# Production
AWS_ACCESS_KEY_ID=<production_key>
AWS_SECRET_ACCESS_KEY=<production_secret>
AWS_REGION=us-east-1
AWS_S3_BUCKET_NAME=prod-document-verification
```

### Enable CORS on S3

```json
[
  {
    "AllowedHeaders": ["*"],
    "AllowedMethods": ["GET", "PUT", "POST", "DELETE"],
    "AllowedOrigins": ["https://your-frontend-domain.com"],
    "ExposeHeaders": []
  }
]
```

## Monitoring

### CloudWatch Metrics
- S3 bucket size
- Request count
- Error rate
- Latency

### Alerts
- High error rate
- Unusual access patterns
- Storage quota exceeded

## Ready! 🚀

AWS S3 integration complete. Documents stored in S3, analysis performed locally, results in MongoDB.
