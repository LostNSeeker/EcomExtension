import cv2
import numpy as np
from PIL import Image
import mediapipe as mp
from typing import Tuple
import asyncio

class ImageProcessor:
    def __init__(self):
        self.mp_selfie_segmentation = mp.solutions.selfie_segmentation
        self.selfie_segmentation = self.mp_selfie_segmentation.SelfieSegmentation(model_selection=1)
        
    async def process_images(self, user_image_path: str, cloth_image_path: str) -> Tuple[Image.Image, Image.Image]:
        """
        Process user and clothing images for virtual try-on
        """
        # Load images
        user_img = cv2.imread(user_image_path)
        cloth_img = cv2.imread(cloth_image_path)
        
        if user_img is None or cloth_img is None:
            raise ValueError("Could not load images")
        
        # Process user image (background removal, normalization)
        processed_user = await self._process_user_image(user_img)
        
        # Process clothing image (segmentation, normalization)
        processed_cloth = await self._process_cloth_image(cloth_img)
        
        return processed_user, processed_cloth
    
    async def _process_user_image(self, image: np.ndarray) -> Image.Image:
        """
        Process user image: remove background, normalize size
        """
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Get segmentation mask
        results = self.selfie_segmentation.process(rgb_image)
        mask = results.segmentation_mask
        
        # Create 3-channel mask
        mask_3channel = np.stack([mask] * 3, axis=-1)
        
        # Apply mask to remove background
        segmented_image = rgb_image * mask_3channel
        
        # Convert to PIL Image
        pil_image = Image.fromarray((segmented_image * 255).astype(np.uint8))
        
        # Resize to standard dimensions (512x512 for Nano Banana)
        pil_image = pil_image.resize((512, 512), Image.Resampling.LANCZOS)
        
        return pil_image
    
    async def _process_cloth_image(self, image: np.ndarray) -> Image.Image:
        """
        Process clothing image: extract garment, normalize
        """
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Simple background removal using color-based segmentation
        # This is a basic implementation - in production, use more sophisticated methods
        processed_cloth = self._extract_garment(rgb_image)
        
        # Convert to PIL Image
        pil_image = Image.fromarray(processed_cloth)
        
        # Resize to standard dimensions
        pil_image = pil_image.resize((512, 512), Image.Resampling.LANCZOS)
        
        return pil_image
    
    def _extract_garment(self, image: np.ndarray) -> np.ndarray:
        """
        Extract garment from clothing image using color-based segmentation
        """
        # Convert to HSV for better color segmentation
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        # Create mask for non-white/light backgrounds
        # This is a simplified approach - in production, use more sophisticated methods
        lower_white = np.array([0, 0, 200])
        upper_white = np.array([180, 30, 255])
        mask = cv2.inRange(hsv, lower_white, upper_white)
        
        # Invert mask to get the garment
        mask = cv2.bitwise_not(mask)
        
        # Apply morphological operations to clean up the mask
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Apply mask to image
        result = image.copy()
        result[mask == 0] = [0, 0, 0]  # Set background to black
        
        return result
