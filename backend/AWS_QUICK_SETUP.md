# AWS S3 Integration - Quick Setup

## 1. Install boto3

```bash
cd c:\PROJECT_\backend
python -m pip install boto3
```

## 2. Create S3 Bucket

### Option A: AWS Console
1. Go to https://console.aws.amazon.com/s3
2. Click "Create bucket"
3. Bucket name: `document-verification-bucket`
4. Region: `us-east-1`
5. Block all public access: ✅ Yes
6. Click "Create bucket"

### Option B: AWS CLI
```bash
aws s3 mb s3://document-verification-bucket --region us-east-1
```

## 3. Create IAM User

1. Go to https://console.aws.amazon.com/iam
2. Users → Add users
3. User name: `document-verification-user`
4. Access type: Programmatic access
5. Attach policy: `AmazonS3FullAccess`
6. Create user
7. **Save Access Key ID and Secret Access Key**

## 4. Update .env File

```env
# Add to backend/.env
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=us-east-1
AWS_S3_BUCKET_NAME=document-verification-bucket
```

## 5. Test Upload

```bash
# Start backend
cd c:\PROJECT_\backend\app
python main.py

# Test upload (in another terminal)
curl -X POST "http://localhost:8000/upload-document" \
  -F "file=@test.pdf"
```

## Architecture

```
Upload Flow:
User → FastAPI → S3 (storage) + Local Temp (analysis) → MongoDB (metadata)

Analysis Flow:
User → FastAPI → Local Temp File → OCR/Forgery/Fraud APIs → MongoDB (results)

Download Flow:
User → FastAPI → S3 Presigned URL → Direct Download
```

## Key Features

✅ **Document Storage**: AWS S3 (permanent)
✅ **Document Analysis**: Local temp files (fast processing)
✅ **Metadata Storage**: MongoDB (searchable)
✅ **Secure Downloads**: Presigned URLs (1-hour expiry)

## API Changes

### New Endpoints

```
POST   /upload-document          # Uploads to S3
GET    /download/{document_id}   # Get presigned URL
DELETE /delete/{document_id}     # Delete from S3 + MongoDB
```

### Existing Endpoints (No Changes)

```
POST /api/ocr/extract/{document_id}      # Uses local temp file
POST /api/forgery/detect/{document_id}   # Uses local temp file
POST /api/fraud/predict/{document_id}    # Uses local temp file
```

## Benefits

1. **Unlimited Storage**: S3 scales automatically
2. **Cost-Effective**: ~$0.023/GB/month
3. **Secure**: IAM-based access control
4. **Fast Analysis**: Local processing
5. **Separation**: Storage ≠ Processing

## Testing

### 1. Upload
```bash
POST /upload-document
Response: { "s3_url": "https://...", "document_id": "..." }
```

### 2. Analyze
```bash
POST /api/ocr/extract/{document_id}
POST /api/forgery/detect/{document_id}
POST /api/fraud/predict/{document_id}
```

### 3. Download
```bash
GET /download/{document_id}
Response: { "download_url": "https://...?presigned" }
```

### 4. Delete
```bash
DELETE /delete/{document_id}
Response: { "success": true }
```

## Cost (Estimated)

- **Storage**: $0.023/GB/month
- **Requests**: $0.005/1000 PUT, $0.0004/1000 GET
- **1000 documents (2MB each)**: ~$0.06/month

## Security

✅ IAM user (not root)
✅ Bucket encryption enabled
✅ Public access blocked
✅ Presigned URLs (temporary)
✅ Access keys in .env (not in code)

## Ready! 🚀

AWS S3 integration complete. Documents stored securely in S3, analyzed locally, results in MongoDB.
