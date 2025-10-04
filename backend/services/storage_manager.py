import os
from pathlib import Path
from typing import Optional
import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()

class StorageManager:
    def __init__(self):
        self.use_cloud_storage = os.getenv("USE_CLOUD_STORAGE", "false").lower() == "true"
        
        if self.use_cloud_storage:
            self.setup_cloud_storage()
        else:
            self.local_storage_path = Path("uploads")
            self.local_storage_path.mkdir(exist_ok=True)
    
    def setup_cloud_storage(self):
        """Setup cloud storage (AWS S3 or Google Cloud Storage)"""
        self.storage_type = os.getenv("STORAGE_TYPE", "s3")
        
        if self.storage_type == "s3":
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
                aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
                region_name=os.getenv("AWS_REGION", "us-east-1")
            )
            self.bucket_name = os.getenv("S3_BUCKET_NAME")
        elif self.storage_type == "gcs":
            # Google Cloud Storage setup would go here
            pass
    
    async def save_image(self, image_data: bytes, filename: str) -> str:
        """Save image and return URL"""
        if self.use_cloud_storage:
            return await self._save_to_cloud(image_data, filename)
        else:
            return await self._save_locally(image_data, filename)
    
    async def _save_locally(self, image_data: bytes, filename: str) -> str:
        """Save image to local storage"""
        file_path = self.local_storage_path / filename
        with open(file_path, "wb") as f:
            f.write(image_data)
        return f"/uploads/{filename}"
    
    async def _save_to_cloud(self, image_data: bytes, filename: str) -> str:
        """Save image to cloud storage"""
        if self.storage_type == "s3":
            try:
                self.s3_client.put_object(
                    Bucket=self.bucket_name,
                    Key=f"tryon/{filename}",
                    Body=image_data,
                    ContentType="image/jpeg"
                )
                return f"https://{self.bucket_name}.s3.amazonaws.com/tryon/{filename}"
            except ClientError as e:
                print(f"Error uploading to S3: {e}")
                # Fallback to local storage
                return await self._save_locally(image_data, filename)
        
        return f"/uploads/{filename}"  # Fallback
    
    async def delete_image(self, filename: str) -> bool:
        """Delete image from storage"""
        if self.use_cloud_storage and self.storage_type == "s3":
            try:
                self.s3_client.delete_object(
                    Bucket=self.bucket_name,
                    Key=f"tryon/{filename}"
                )
                return True
            except ClientError as e:
                print(f"Error deleting from S3: {e}")
                return False
        else:
            file_path = self.local_storage_path / filename
            if file_path.exists():
                file_path.unlink()
                return True
        return False
