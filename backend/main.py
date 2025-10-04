from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
import uuid
from typing import List
import asyncio
from pathlib import Path

from services.image_processor import ImageProcessor
from services.nano_banana_client import NanoBananaClient
from services.storage_manager import StorageManager
from models.schemas import TryOnRequest, TryOnResponse

app = FastAPI(title="Virtual Try-On API", version="1.0.0")

# CORS middleware for browser extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your extension's origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
image_processor = ImageProcessor()
nano_banana_client = NanoBananaClient()
storage_manager = StorageManager()

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/")
async def root():
    return {"message": "Virtual Try-On API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/api/v1/generate-tryon", response_model=TryOnResponse)
async def generate_tryon(
    user_image: UploadFile = File(...),
    cloth_image: UploadFile = File(...)
):
    """
    Generate virtual try-on images using user photo and clothing image
    """
    try:
        # Validate file types
        if not user_image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="User image must be an image file")
        
        if not cloth_image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="Clothing image must be an image file")

        # Generate unique session ID
        session_id = str(uuid.uuid4())
        
        # Save uploaded images
        user_path = UPLOAD_DIR / f"{session_id}_user.jpg"
        cloth_path = UPLOAD_DIR / f"{session_id}_cloth.jpg"
        
        with open(user_path, "wb") as f:
            content = await user_image.read()
            f.write(content)
        
        with open(cloth_path, "wb") as f:
            content = await cloth_image.read()
            f.write(content)

        # Process images (segmentation, normalization)
        processed_user, processed_cloth = await image_processor.process_images(
            str(user_path), str(cloth_path)
        )

        # Generate try-on images using Nano Banana
        generated_images = await nano_banana_client.generate_tryon(
            processed_user, processed_cloth, num_variations=4
        )

        # Save results and get URLs
        result_urls = []
        for i, image in enumerate(generated_images):
            result_path = UPLOAD_DIR / f"{session_id}_result_{i}.jpg"
            image.save(result_path)
            
            # In production, upload to cloud storage and return CDN URLs
            result_urls.append({
                "url": f"/uploads/{result_path.name}",
                "index": i
            })

        # Clean up temporary files
        user_path.unlink(missing_ok=True)
        cloth_path.unlink(missing_ok=True)

        return TryOnResponse(
            session_id=session_id,
            results=result_urls,
            status="success"
        )

    except Exception as e:
        # Clean up on error
        for path in [user_path, cloth_path]:
            if 'path' in locals() and path.exists():
                path.unlink(missing_ok=True)
        
        raise HTTPException(status_code=500, detail=f"Error generating try-on: {str(e)}")

@app.get("/uploads/{filename}")
async def serve_uploaded_file(filename: str):
    """Serve uploaded files (in production, use CDN)"""
    file_path = UPLOAD_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    from fastapi.responses import FileResponse
    return FileResponse(file_path)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
