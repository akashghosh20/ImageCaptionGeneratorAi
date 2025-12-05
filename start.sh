#!/bin/bash

# Image Caption Generator - Startup Script
# This script starts all three services

echo "🚀 Starting Image Caption Generator Application..."
echo ""

# Check if models directory exists
if [ ! -d "models" ]; then
    echo "⚠️  Warning: models/ directory not found!"
    echo "Please train and save your model first (see SETUP.md)"
    echo ""
fi

# Start Python API
echo "📡 Starting Python Flask API..."
cd python-api
python app.py &
PYTHON_PID=$!
cd ..

# Wait a bit for Python API to start
sleep 3

# Start Backend
echo "🔧 Starting Express Backend..."
cd backend
npm start &
BACKEND_PID=$!
cd ..

# Wait a bit for Backend to start
sleep 3

# Start Frontend
echo "⚛️  Starting React Frontend..."
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ All services started!"
echo ""
echo "📝 Process IDs:"
echo "   Python API: $PYTHON_PID"
echo "   Backend: $BACKEND_PID"
echo "   Frontend: $FRONTEND_PID"
echo ""
echo "🌐 Frontend: http://localhost:3000"
echo "🔧 Backend: http://localhost:5000"
echo "📡 Python API: http://localhost:5001"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user interrupt
trap "kill $PYTHON_PID $BACKEND_PID $FRONTEND_PID; exit" INT
wait



