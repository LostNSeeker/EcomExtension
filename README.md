# Virtual Try-On Browser Extension

A browser extension that allows users to virtually try on clothes and accessories using AI-powered image generation with Nano Banana.

## Features

- 🖼️ Upload user photos and clothing/accessory images
- 🤖 AI-powered virtual try-on using Nano Banana
- 🎨 Multiple generated variations
- 📱 Clean, modern UI built with React
- 🚀 Fast API backend with FastAPI
- 🐳 Docker support for easy deployment

## Architecture

### Frontend (Browser Extension)
- **Manifest V3** Chrome extension
- **React** with Tailwind CSS for UI
- Image upload and preview functionality
- Results carousel/grid display

### Backend (API)
- **FastAPI** for high-performance API
- **Nano Banana** integration for AI image generation
- **OpenCV & MediaPipe** for image preprocessing
- **Docker** containerization

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp env_example.txt .env

# Edit .env file with your Nano Banana API key
# NANO_BANANA_API_KEY=your_api_key_here

# Run the backend
python main.py
```

The API will be available at `http://localhost:8000`

### 2. Extension Setup

1. Open Chrome and go to `chrome://extensions/`
2. Enable "Developer mode"
3. Click "Load unpacked" and select the extension directory
4. The extension icon will appear in your browser toolbar

### 3. Using Docker (Recommended)

```bash
cd backend

# Build and run with Docker Compose
docker-compose up --build

# Or run just the API
docker build -t virtual-tryon-api .
docker run -p 8000:8000 virtual-tryon-api
```

## API Endpoints

### POST `/api/v1/generate-tryon`
Generate virtual try-on images

**Request:**
- `user_image`: User photo (multipart/form-data)
- `cloth_image`: Clothing/accessory image (multipart/form-data)

**Response:**
```json
{
  "session_id": "uuid",
  "results": [
    {
      "url": "/uploads/result_0.jpg",
      "index": 0
    }
  ],
  "status": "success"
}
```

### GET `/health`
Health check endpoint

## Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Nano Banana API Configuration
NANO_BANANA_API_KEY=your_nano_banana_api_key_here

# Storage Configuration
USE_CLOUD_STORAGE=false
STORAGE_TYPE=s3

# AWS S3 Configuration (optional)
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=us-east-1
S3_BUCKET_NAME=your_bucket_name
```

### Nano Banana Setup

1. Sign up at [Nano Banana](https://nanobanana.ai)
2. Get your API key
3. Add it to your `.env` file

## Development

### Backend Development

```bash
cd backend

# Install development dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Extension Development

1. Make changes to extension files
2. Go to `chrome://extensions/`
3. Click the refresh button on your extension
4. Test your changes

## Production Deployment

### Using Docker

```bash
# Build production image
docker build -t virtual-tryon-api:latest .

# Run with environment variables
docker run -d \
  -p 8000:8000 \
  -e NANO_BANANA_API_KEY=your_key \
  -e USE_CLOUD_STORAGE=true \
  virtual-tryon-api:latest
```

### Cloud Deployment

The application is ready for deployment on:
- **Google Cloud Run**
- **AWS ECS/Fargate**
- **Azure Container Instances**
- **Heroku**

## File Structure

```
Extension/
├── manifest.json              # Chrome extension manifest
├── popup.html                 # Extension popup HTML
├── popup.js                   # React app for extension UI
├── content.js                 # Content script
├── backend/
│   ├── main.py               # FastAPI application
│   ├── requirements.txt      # Python dependencies
│   ├── Dockerfile           # Docker configuration
│   ├── docker-compose.yml   # Docker Compose setup
│   ├── models/
│   │   └── schemas.py       # Pydantic models
│   └── services/
│       ├── image_processor.py    # Image preprocessing
│       ├── nano_banana_client.py # Nano Banana integration
│       └── storage_manager.py    # File storage management
└── README.md
```

## Troubleshooting

### Common Issues

1. **Extension not loading**: Check manifest.json syntax
2. **API connection failed**: Ensure backend is running on port 8000
3. **Image generation fails**: Verify Nano Banana API key
4. **CORS errors**: Check CORS settings in main.py

### Debug Mode

Enable debug mode by setting `DEBUG=true` in your `.env` file.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the API documentation at `http://localhost:8000/docs`
