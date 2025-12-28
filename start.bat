@echo off
echo 🚀 Starting Purchase Order Tracking System...

REM Check if Docker is available
docker --version >nul 2>&1
if %errorlevel% == 0 (
    docker-compose --version >nul 2>&1
    if %errorlevel% == 0 (
        echo 📦 Using Docker Compose...
        docker-compose up --build
        goto :end
    )
)

echo 🔧 Docker not found, starting manually...

REM Start backend
echo 🔙 Starting backend...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
pip install -r requirements.txt

REM Start backend server
start "Backend Server" python -m uvicorn main:app --reload --port 8000

cd ..

REM Start frontend
echo 🎨 Starting frontend...
cd frontend

REM Install dependencies
call npm install

REM Start frontend server
start "Frontend Server" npm run dev

cd ..

echo ✅ System started!
echo 🔙 Backend: http://localhost:8000
echo 🎨 Frontend: http://localhost:3000
echo 👤 Default admin login: admin / admin123

:end
pause