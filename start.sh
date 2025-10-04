#!/bin/bash

echo "🚀 Starting Virtual Try-On Extension Setup..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9+ first."
    exit 1
fi

# Check if Docker is installed (optional)
if command -v docker &> /dev/null; then
    echo "✅ Docker found - you can use Docker for deployment"
    USE_DOCKER=true
else
    echo "⚠️  Docker not found - will use local Python setup"
    USE_DOCKER=false
fi

# Setup backend
echo "📦 Setting up backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp env_example.txt .env
    echo "⚠️  Please edit .env file and add your Nano Banana API key"
fi

# Create uploads directory
mkdir -p uploads

echo "✅ Backend setup complete!"

# Start backend
echo "🚀 Starting backend server..."
if [ "$USE_DOCKER" = true ]; then
    echo "Using Docker Compose..."
    docker-compose up --build -d
    echo "Backend running at http://localhost:8000"
else
    echo "Using local Python..."
    python main.py &
    BACKEND_PID=$!
    echo "Backend running at http://localhost:8000 (PID: $BACKEND_PID)"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit backend/.env and add your Nano Banana API key"
echo "2. Load the extension in Chrome:"
echo "   - Go to chrome://extensions/"
echo "   - Enable Developer mode"
echo "   - Click 'Load unpacked' and select this directory"
echo "3. Test the extension by clicking the icon in your browser"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo "Health Check: http://localhost:8000/health"
