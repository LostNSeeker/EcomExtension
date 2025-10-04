# Virtual Try-On Extension - Usage Guide

## Quick Start

### 1. Start the Backend

```bash
# Option 1: Using the start script (recommended)
./start.sh

# Option 2: Manual setup
cd backend
pip install -r requirements.txt
python main.py
```

### 2. Load the Extension

1. Open Chrome and go to `chrome://extensions/`
2. Enable "Developer mode" (toggle in top right)
3. Click "Load unpacked"
4. Select the `/Users/user/Extension` directory
5. The extension icon (👗) will appear in your browser toolbar

### 3. Test the Extension

1. Click the extension icon in your browser toolbar
2. Upload a photo of yourself
3. Upload a clothing/accessory image
4. Click "Generate Try-On"
5. View the generated results in the grid

## API Testing

Run the test script to verify everything works:

```bash
python test_extension.py
```

This will:
- Check if the API is running
- Test the health endpoint
- Generate test images
- Test the try-on generation
- Verify result accessibility

## Configuration

### Nano Banana API (Optional)

For production-quality results, get a Nano Banana API key:

1. Sign up at [nanobanana.ai](https://nanobanana.ai)
2. Get your API key
3. Add it to `backend/.env`:
   ```
   NANO_BANANA_API_KEY=your_api_key_here
   ```

Without the API key, the extension uses a local fallback model.

### Environment Variables

Edit `backend/.env`:

```env
# Required for production
NANO_BANANA_API_KEY=your_key_here

# Optional cloud storage
USE_CLOUD_STORAGE=false
STORAGE_TYPE=s3
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
S3_BUCKET_NAME=your_bucket
```

## Troubleshooting

### Extension Not Loading
- Check that `manifest.json` is valid
- Ensure all files are in the correct directory
- Check Chrome's developer console for errors

### API Connection Failed
- Verify backend is running on port 8000
- Check `http://localhost:8000/health`
- Ensure no firewall blocking the connection

### Image Generation Fails
- Check backend logs for errors
- Verify image formats (JPEG/PNG supported)
- Try with smaller images (under 5MB)

### Poor Quality Results
- Use high-quality, well-lit photos
- Ensure clothing images have clear backgrounds
- Consider getting a Nano Banana API key for better results

## File Structure

```
Extension/
├── manifest.json          # Chrome extension config
├── popup.html            # Extension popup
├── popup.js              # React UI
├── content.js            # Content script
├── start.sh              # Setup script
├── test_extension.py     # Test script
├── README.md             # Documentation
├── USAGE.md              # This file
└── backend/
    ├── main.py           # FastAPI app
    ├── requirements.txt  # Dependencies
    ├── Dockerfile        # Docker config
    ├── docker-compose.yml
    ├── models/           # Data models
    └── services/         # Business logic
```

## Development

### Backend Development
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Extension Development
1. Make changes to extension files
2. Go to `chrome://extensions/`
3. Click refresh on your extension
4. Test changes

### API Documentation
Visit `http://localhost:8000/docs` for interactive API documentation.

## Production Deployment

### Using Docker
```bash
cd backend
docker-compose up --build
```

### Cloud Deployment
The app is ready for deployment on:
- Google Cloud Run
- AWS ECS/Fargate
- Azure Container Instances
- Heroku

## Support

For issues:
1. Check the troubleshooting section
2. Run the test script
3. Check backend logs
4. Review API documentation at `/docs`
