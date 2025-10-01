@echo off
REM Movie Rating Platform Setup Script for Windows

echo 🎬 Movie Rating Platform Setup
echo ================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ and try again.
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is not installed. Please install Node.js 16+ and try again.
    pause
    exit /b 1
)

echo ✅ Python and Node.js are installed

REM Setup Backend
echo.
echo 🔧 Setting up Backend...
cd backend

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

REM Set up environment file
if not exist ".env" (
    echo Creating environment file...
    copy env.example .env
    echo ⚠️  Please edit backend\.env with your configuration
)

REM Run migrations
echo Running database migrations...
alembic upgrade head

echo ✅ Backend setup complete!

REM Setup Frontend
echo.
echo 🔧 Setting up Frontend...
cd ..\frontend

REM Install dependencies
echo Installing Node.js dependencies...
npm install

echo ✅ Frontend setup complete!

echo.
echo 🚀 Setup Complete!
echo ==================
echo.
echo To start the application:
echo.
echo 1. Start the backend:
echo    cd backend
echo    venv\Scripts\activate
echo    uvicorn main:app --reload
echo.
echo 2. Start the frontend (in a new terminal):
echo    cd frontend
echo    npm start
echo.
echo 3. Open your browser to:
echo    http://localhost:3000
echo.
echo 4. API documentation available at:
echo    http://localhost:8000/docs
echo.
echo Happy coding! 🎉
pause
