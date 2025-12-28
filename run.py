#!/usr/bin/env python3
"""
Simple run script for Purchase Order Tracking System
Handles database initialization and starts the application
"""

import os
import sys
import subprocess
import time
import threading
from pathlib import Path

def print_banner():
    """Print application banner"""
    print("=" * 60)
    print("🚀 Purchase Order Tracking System")
    print("=" * 60)
    print("Starting application...")
    print()

def check_dependencies():
    """Check if required dependencies are available"""
    print("🔍 Checking dependencies...")
    
    # Check Python
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    print("✅ Python version OK")
    
    # Check if we're in the right directory
    if not os.path.exists("backend/main.py"):
        print("❌ Please run this script from the project root directory")
        return False
    print("✅ Project structure OK")
    
    # Check backend dependencies
    try:
        os.chdir("backend")
        result = subprocess.run([sys.executable, "-c", "import fastapi, sqlalchemy, uvicorn"], 
                              capture_output=True, text=True)
        os.chdir("..")
        if result.returncode != 0:
            print("❌ Backend dependencies missing. Installing...")
            return install_backend_deps()
        print("✅ Backend dependencies OK")
    except Exception as e:
        print(f"❌ Error checking backend dependencies: {e}")
        return False
    
    return True

def install_backend_deps():
    """Install backend dependencies"""
    try:
        os.chdir("backend")
        print("📦 Installing backend dependencies...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                              check=True)
        os.chdir("..")
        print("✅ Backend dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install backend dependencies: {e}")
        os.chdir("..")
        return False

def setup_database():
    """Initialize database if needed"""
    print("🗄️  Setting up database...")
    
    try:
        # Run database initialization
        result = subprocess.run([sys.executable, "manage_db.py", "check"], 
                              capture_output=True, text=True)
        
        if "No users found" in result.stdout or result.returncode != 0:
            print("📋 Initializing database...")
            subprocess.run([sys.executable, "manage_db.py", "init"], check=True)
            print("✅ Database initialized with admin user")
        else:
            print("✅ Database already configured")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Database setup failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        return False

def start_backend():
    """Start the backend server"""
    print("🔙 Starting backend server...")
    
    os.chdir("backend")
    try:
        # Start uvicorn server
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", "main:app", 
            "--reload", "--port", "8000", "--host", "0.0.0.0"
        ])
        os.chdir("..")
        return process
    except Exception as e:
        print(f"❌ Failed to start backend: {e}")
        os.chdir("..")
        return None

def start_frontend():
    """Start the frontend server"""
    print("🎨 Starting frontend server...")
    
    # Check if node_modules exists
    if not os.path.exists("frontend/node_modules"):
        print("📦 Installing frontend dependencies...")
        os.chdir("frontend")
        try:
            subprocess.run(["npm", "install"], check=True)
            os.chdir("..")
            print("✅ Frontend dependencies installed")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install frontend dependencies: {e}")
            os.chdir("..")
            return None
        except FileNotFoundError:
            print("❌ npm not found. Please install Node.js")
            os.chdir("..")
            return None
    
    os.chdir("frontend")
    try:
        # Start development server
        process = subprocess.Popen(["npm", "run", "dev"])
        os.chdir("..")
        return process
    except FileNotFoundError:
        print("❌ npm not found. Please install Node.js")
        os.chdir("..")
        return None
    except Exception as e:
        print(f"❌ Failed to start frontend: {e}")
        os.chdir("..")
        return None

def wait_for_server(url, timeout=30):
    """Wait for server to be ready"""
    import requests
    
    for i in range(timeout):
        try:
            response = requests.get(url, timeout=1)
            return True
        except:
            time.sleep(1)
    return False

def main():
    """Main function"""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Dependency check failed. Please install required software.")
        return 1
    
    # Setup database
    if not setup_database():
        print("\n❌ Database setup failed.")
        return 1
    
    # Start backend
    backend_process = start_backend()
    if not backend_process:
        print("\n❌ Failed to start backend server.")
        return 1
    
    # Wait a moment for backend to start
    print("⏳ Waiting for backend to start...")
    time.sleep(3)
    
    # Check if backend is running
    if wait_for_server("http://localhost:8000/docs", timeout=10):
        print("✅ Backend server is running")
    else:
        print("⚠️  Backend server may not be ready yet")
    
    # Start frontend
    frontend_process = start_frontend()
    if not frontend_process:
        print("\n⚠️  Frontend server failed to start, but backend is running.")
        print("You can still access the API at: http://localhost:8000/docs")
    else:
        print("✅ Frontend server starting...")
        time.sleep(2)
    
    # Print access information
    print("\n" + "=" * 60)
    print("🎉 Application Started Successfully!")
    print("=" * 60)
    print("🌐 Frontend: http://localhost:3000")
    print("🔙 Backend API: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print()
    print("👤 Default Login:")
    print("   Username: admin")
    print("   Password: admin123")
    print()
    print("Press Ctrl+C to stop the servers")
    print("=" * 60)
    
    try:
        # Wait for processes
        if frontend_process:
            frontend_process.wait()
        backend_process.wait()
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down servers...")
        if frontend_process:
            frontend_process.terminate()
        backend_process.terminate()
        
        # Wait for graceful shutdown
        time.sleep(2)
        
        # Force kill if needed
        try:
            if frontend_process and frontend_process.poll() is None:
                frontend_process.kill()
            if backend_process.poll() is None:
                backend_process.kill()
        except:
            pass
        
        print("✅ Servers stopped")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())