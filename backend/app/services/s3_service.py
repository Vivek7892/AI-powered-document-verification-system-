import boto3
from botocore.exceptions import ClientError
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class S3Service:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            region_name=os.getenv('AWS_REGION', 'us-east-1')
        )
        self.bucket_name = os.getenv('AWS_S3_BUCKET_NAME')
    
    def upload_file(self, file_path: str, object_name: str) -> Optional[str]:
        """Upload file to S3 bucket"""
        try:
            self.s3_client.upload_file(file_path, self.bucket_name, object_name)
            # Generate URL
            url = f"https://{self.bucket_name}.s3.amazonaws.com/{object_name}"
            return url
        except ClientError as e:
            print(f"Error uploading to S3: {e}")
            return None
    
    def download_file(self, object_name: str, file_path: str) -> bool:
        """Download file from S3 bucket"""
        try:
            self.s3_client.download_file(self.bucket_name, object_name, file_path)
            return True
        except ClientError as e:
            print(f"Error downloading from S3: {e}")
            return False
    
    def delete_file(self, object_name: str) -> bool:
        """Delete file from S3 bucket"""
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=object_name)
            return True
        except ClientError as e:
            print(f"Error deleting from S3: {e}")
            return False
    
    def generate_presigned_url(self, object_name: str, expiration: int = 3600) -> Optional[str]:
        """Generate presigned URL for temporary access"""
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': object_name},
                ExpiresIn=expiration
            )
            return url
        except ClientError as e:
            print(f"Error generating presigned URL: {e}")
            return None
    
    def list_files(self, prefix: str = '') -> list:
        """List files in S3 bucket"""
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            return [obj['Key'] for obj in response.get('Contents', [])]
        except ClientError as e:
            print(f"Error listing S3 files: {e}")
            return []
