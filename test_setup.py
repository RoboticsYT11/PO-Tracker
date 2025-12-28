#!/usr/bin/env python3
"""
Test script to verify the Purchase Order Tracking System setup
"""

import os
import sys
import subprocess
import json

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required. Current version:", sys.version)
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def check_node_version():
    """Check if Node.js is installed"""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Node.js {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    print("❌ Node.js not found")
    return False

def check_npm_version():
    """Check if npm is installed"""
    try:
        result = subprocess.run(['npm', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ npm {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    print("❌ npm not found")
    return False

def check_docker():
    """Check if Docker is available"""
    try:
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {result.stdout.strip()}")
            
            # Check docker-compose
            result = subprocess.run(['docker-compose', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ {result.stdout.strip()}")
                return True
            else:
                print("❌ docker-compose not found")
                return False
    except FileNotFoundError:
        pass
    print("❌ Docker not found")
    return False

def check_file_structure():
    """Check if all required files exist"""
    required_files = [
        'README.md',
        'docker-compose.yml',
        'backend/main.py',
        'backend/requirements.txt',
        'backend/models.py',
        'backend/schemas.py',
        'backend/auth.py',
        'backend/utils.py',
        'backend/database.py',
        'backend/.env',
        'frontend/package.json',
        'frontend/src/App.jsx',
        'frontend/src/main.jsx',
        'frontend/index.html',
        'start.sh',
        'start.bat'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
        else:
            print(f"✅ {file_path}")
    
    if missing_files:
        print("\n❌ Missing files:")
        for file_path in missing_files:
            print(f"   - {file_path}")
        return False
    
    return True

def check_backend_dependencies():
    """Check if backend dependencies can be installed"""
    try:
        os.chdir('backend')
        result = subprocess.run([sys.executable, '-m', 'pip', 'check'], capture_output=True, text=True)
        os.chdir('..')
        if result.returncode == 0:
            print("✅ Backend dependencies check passed")
            return True
        else:
            print("❌ Backend dependencies issues:", result.stdout)
            return False
    except Exception as e:
        print(f"❌ Backend dependencies check failed: {e}")
        return False

def check_frontend_dependencies():
    """Check if frontend package.json is valid"""
    try:
        with open('frontend/package.json', 'r') as f:
            package_data = json.load(f)
        
        required_deps = ['react', 'react-dom', 'react-router-dom', 'axios']
        missing_deps = []
        
        dependencies = package_data.get('dependencies', {})
        for dep in required_deps:
            if dep not in dependencies:
                missing_deps.append(dep)
        
        if missing_deps:
            print(f"❌ Missing frontend dependencies: {missing_deps}")
            return False
        
        print("✅ Frontend dependencies check passed")
        return True
    except Exception as e:
        print(f"❌ Frontend dependencies check failed: {e}")
        return False

def main():
    """Run all checks"""
    print("🔍 Purchase Order Tracking System - Setup Verification\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Node.js", check_node_version),
        ("npm", check_npm_version),
        ("Docker", check_docker),
        ("File Structure", check_file_structure),
        ("Backend Dependencies", check_backend_dependencies),
        ("Frontend Dependencies", check_frontend_dependencies),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n📋 Checking {name}...")
        result = check_func()
        results.append((name, result))
    
    print("\n" + "="*50)
    print("📊 SUMMARY")
    print("="*50)
    
    passed = 0
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
        if result:
            passed += 1
    
    print(f"\nPassed: {passed}/{len(results)}")
    
    if passed == len(results):
        print("\n🎉 All checks passed! Your system is ready.")
        print("\n🚀 To start the application:")
        print("   Option 1 (Docker): docker-compose up --build")
        print("   Option 2 (Manual): Run start.sh (Linux/Mac) or start.bat (Windows)")
        print("\n👤 Default login: admin / admin123")
    else:
        print(f"\n⚠️  {len(results) - passed} checks failed. Please fix the issues above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())