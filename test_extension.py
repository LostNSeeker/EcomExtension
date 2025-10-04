#!/usr/bin/env python3
"""
Test script for the Virtual Try-On Extension
"""

import requests
import json
import os
from pathlib import Path

def test_api_health():
    """Test if the API is running"""
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✅ API is running and healthy")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the backend is running on port 8000")
        return False

def test_api_docs():
    """Test if API documentation is accessible"""
    try:
        response = requests.get("http://localhost:8000/docs")
        if response.status_code == 200:
            print("✅ API documentation is accessible at http://localhost:8000/docs")
            return True
        else:
            print(f"❌ API docs not accessible: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot access API docs")
        return False

def create_test_images():
    """Create simple test images for testing"""
    from PIL import Image, ImageDraw
    import numpy as np
    
    # Create a simple user image (person silhouette)
    user_img = Image.new('RGB', (512, 512), color='lightblue')
    draw = ImageDraw.Draw(user_img)
    
    # Draw a simple person silhouette
    draw.ellipse([200, 50, 312, 162], fill='pink')  # Head
    draw.rectangle([240, 162, 272, 300], fill='pink')  # Body
    draw.rectangle([200, 200, 240, 350], fill='pink')  # Left arm
    draw.rectangle([272, 200, 312, 350], fill='pink')  # Right arm
    draw.rectangle([240, 300, 260, 450], fill='pink')  # Left leg
    draw.rectangle([252, 300, 272, 450], fill='pink')  # Right leg
    
    user_img.save('test_user.jpg')
    print("✅ Created test user image: test_user.jpg")
    
    # Create a simple clothing image (shirt)
    cloth_img = Image.new('RGB', (512, 512), color='white')
    draw = ImageDraw.Draw(cloth_img)
    
    # Draw a simple shirt
    draw.rectangle([150, 100, 362, 300], fill='red', outline='darkred', width=3)
    draw.rectangle([100, 150, 150, 250], fill='red', outline='darkred', width=3)  # Left sleeve
    draw.rectangle([362, 150, 412, 250], fill='red', outline='darkred', width=3)  # Right sleeve
    
    cloth_img.save('test_cloth.jpg')
    print("✅ Created test clothing image: test_cloth.jpg")
    
    return 'test_user.jpg', 'test_cloth.jpg'

def test_tryon_generation():
    """Test the try-on generation endpoint"""
    print("\n🧪 Testing try-on generation...")
    
    # Create test images
    user_file, cloth_file = create_test_images()
    
    try:
        # Prepare files for upload
        with open(user_file, 'rb') as f:
            user_data = f.read()
        with open(cloth_file, 'rb') as f:
            cloth_data = f.read()
        
        # Test the API endpoint
        files = {
            'user_image': ('user.jpg', user_data, 'image/jpeg'),
            'cloth_image': ('cloth.jpg', cloth_data, 'image/jpeg')
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate-tryon",
            files=files,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Try-on generation successful!")
            print(f"   Session ID: {result.get('session_id')}")
            print(f"   Generated {len(result.get('results', []))} variations")
            
            # Test accessing the generated images
            for i, result_item in enumerate(result.get('results', [])):
                img_url = f"http://localhost:8000{result_item['url']}"
                img_response = requests.get(img_url)
                if img_response.status_code == 200:
                    print(f"   ✅ Result image {i+1} accessible")
                else:
                    print(f"   ❌ Result image {i+1} not accessible")
            
            return True
        else:
            print(f"❌ Try-on generation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error during try-on generation: {e}")
        return False
    finally:
        # Clean up test images
        for file in [user_file, cloth_file]:
            if os.path.exists(file):
                os.remove(file)

def main():
    """Run all tests"""
    print("🚀 Virtual Try-On Extension Test Suite")
    print("=" * 50)
    
    # Test API health
    if not test_api_health():
        print("\n❌ API is not running. Please start the backend first:")
        print("   cd backend && python main.py")
        return
    
    # Test API docs
    test_api_docs()
    
    # Test try-on generation
    test_tryon_generation()
    
    print("\n" + "=" * 50)
    print("🎉 Test suite completed!")
    print("\nNext steps:")
    print("1. Load the extension in Chrome (chrome://extensions/)")
    print("2. Test the extension UI")
    print("3. Upload real images and test the full workflow")

if __name__ == "__main__":
    main()
