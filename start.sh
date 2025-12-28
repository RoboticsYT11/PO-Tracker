#!/bin/bash

echo "🚀 Starting Purchase Order Tracking System..."

# Check if Docker is available
if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
    echo "📦 Using Docker Compose..."
    docker-compose up --build
else
    echo "🔧 Docker not found, starting manually..."
    
    # Start backend
    echo "🔙 Starting backend..."
    cd backend
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        python -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    pip install -r requirements.txt
    
    # Start backend server
    python -m uvicorn main:app --reload --port 8000 &
    BACKEND_PID=$!
    
    cd ..
    
    # Start frontend
    echo "🎨 Starting frontend..."
    cd frontend
    
    # Install dependencies
    npm install
    
    # Start frontend server
    npm run dev &
    FRONTEND_PID=$!
    
    cd ..
    
    echo "✅ System started!"
    echo "🔙 Backend: http://localhost:8000"
    echo "🎨 Frontend: http://localhost:3000"
    echo "👤 Default admin login: admin / admin123"
    
    # Wait for both processes
    wait $BACKEND_PID $FRONTEND_PID
fi