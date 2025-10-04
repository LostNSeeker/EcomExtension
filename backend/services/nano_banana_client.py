import requests
import base64
import io
from PIL import Image
from typing import List
import asyncio
import os
from dotenv import load_dotenv
from .local_ai_model import LocalAIModel, AdvancedImageBlender

load_dotenv()

class NanoBananaClient:
    def __init__(self):
        self.api_key = os.getenv("NANO_BANANA_API_KEY")
        self.base_url = "https://api.nanobanana.ai"
        
        # Fallback to local implementation if API key not available
        if not self.api_key:
            print("Warning: Nano Banana API key not found. Using local fallback.")
            self.use_local = True
            self.local_model = LocalAIModel()
            self.image_blender = AdvancedImageBlender()
        else:
            self.use_local = False
    
    async def generate_tryon(self, user_image: Image.Image, cloth_image: Image.Image, num_variations: int = 4) -> List[Image.Image]:
        """
        Generate virtual try-on images using Nano Banana or local fallback
        """
        if self.use_local:
            return await self._generate_local_tryon(user_image, cloth_image, num_variations)
        else:
            return await self._generate_nano_banana_tryon(user_image, cloth_image, num_variations)
    
    async def _generate_nano_banana_tryon(self, user_image: Image.Image, cloth_image: Image.Image, num_variations: int) -> List[Image.Image]:
        """
        Generate try-on using Nano Banana API
        """
        try:
            # Convert images to base64
            user_b64 = self._image_to_base64(user_image)
            cloth_b64 = self._image_to_base64(cloth_image)
            
            # Prepare request payload
            payload = {
                "user_image": user_b64,
                "cloth_image": cloth_b64,
                "num_variations": num_variations,
                "style": "realistic",
                "quality": "high"
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Make API request
            response = requests.post(
                f"{self.base_url}/v1/tryon",
                json=payload,
                headers=headers,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_images = []
                
                for img_data in result.get("images", []):
                    img = self._base64_to_image(img_data)
                    generated_images.append(img)
                
                return generated_images
            else:
                print(f"Nano Banana API error: {response.status_code}")
                # Fallback to local generation
                return await self._generate_local_tryon(user_image, cloth_image, num_variations)
                
        except Exception as e:
            print(f"Error with Nano Banana API: {e}")
            # Fallback to local generation
            return await self._generate_local_tryon(user_image, cloth_image, num_variations)
    
    async def _generate_local_tryon(self, user_image: Image.Image, cloth_image: Image.Image, num_variations: int) -> List[Image.Image]:
        """
        Local fallback implementation for virtual try-on using advanced blending
        """
        try:
            # Try using the local AI model first
            generated_images = self.local_model.generate_tryon(user_image, cloth_image, num_variations)
            return generated_images
        except Exception as e:
            print(f"Local AI model failed: {e}. Using fallback blending.")
            # Fallback to advanced blending
            generated_images = []
            
            for i in range(num_variations):
                result = self._create_advanced_composite(user_image, cloth_image, variation=i)
                generated_images.append(result)
            
            return generated_images
    
    def _create_composite_image(self, user_image: Image.Image, cloth_image: Image.Image, variation: int = 0) -> Image.Image:
        """
        Create a composite image as a placeholder for virtual try-on
        This is a simplified implementation for demonstration
        """
        # Resize images to same dimensions
        user_img = user_image.resize((512, 512))
        cloth_img = cloth_image.resize((512, 512))
        
        # Create a new image with user as base
        result = user_img.copy()
        
        # Simple blending - in production, use proper garment fitting algorithms
        if variation == 0:
            # Overlay clothing on upper body area
            result.paste(cloth_img, (0, 0), cloth_img.convert("RGBA"))
        elif variation == 1:
            # Different blending mode
            result = Image.blend(result, cloth_img, 0.3)
        elif variation == 2:
            # Another variation
            result = Image.blend(result, cloth_img, 0.5)
        else:
            # Final variation
            result = Image.blend(result, cloth_img, 0.7)
        
        return result
    
    def _create_advanced_composite(self, user_image: Image.Image, cloth_image: Image.Image, variation: int = 0) -> Image.Image:
        """
        Create advanced composite using image blending techniques
        """
        # Adjust lighting
        adjusted_cloth = self.image_blender.apply_lighting_adjustment(user_image, cloth_image)
        
        # Create garment mask
        mask = self.image_blender.create_garment_mask(adjusted_cloth)
        
        # Apply different blending techniques based on variation
        if variation == 0:
            # Simple overlay
            result = Image.blend(user_image, adjusted_cloth, 0.4)
        elif variation == 1:
            # Poisson-like blending
            result = self.image_blender.blend_with_poisson(user_image, adjusted_cloth, mask)
        elif variation == 2:
            # More subtle blending
            result = Image.blend(user_image, adjusted_cloth, 0.2)
        else:
            # Strong blending
            result = Image.blend(user_image, adjusted_cloth, 0.6)
        
        return result
    
    def _image_to_base64(self, image: Image.Image) -> str:
        """Convert PIL Image to base64 string"""
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG")
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return img_str
    
    def _base64_to_image(self, img_str: str) -> Image.Image:
        """Convert base64 string to PIL Image"""
        img_data = base64.b64decode(img_str)
        return Image.open(io.BytesIO(img_data))
