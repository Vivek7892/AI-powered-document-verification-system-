# Test Upload Endpoint

## Using cURL (Windows CMD)

```cmd
curl -X POST "http://localhost:8000/upload-document" ^
  -H "accept: application/json" ^
  -H "Content-Type: multipart/form-data" ^
  -F "file=@test.pdf"
```

## Using cURL (PowerShell)

```powershell
curl.exe -X POST "http://localhost:8000/upload-document" `
  -H "accept: application/json" `
  -H "Content-Type: multipart/form-data" `
  -F "file=@test.pdf"
```

## Using Python requests

```python
import requests

url = "http://localhost:8000/upload-document"
files = {"file": open("test.pdf", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

## Using Swagger UI

1. Go to http://localhost:8000/docs
2. Find POST /upload-document
3. Click "Try it out"
4. Choose a file (PDF, JPG, or PNG)
5. Click "Execute"

## Expected Response

```json
{
  "success": true,
  "message": "Document uploaded successfully",
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "test.pdf",
  "file_size": 245678,
  "file_type": ".pdf",
  "upload_date": "2024-01-15T10:30:45.123456"
}
```

## Validation Rules

- **Allowed file types:** .pdf, .jpg, .jpeg, .png
- **Max file size:** 10MB (10485760 bytes)
- **Unique document ID:** Auto-generated UUID
- **Storage:** Files saved in `uploads/` folder
- **Database:** Metadata stored in MongoDB `documents` collection
