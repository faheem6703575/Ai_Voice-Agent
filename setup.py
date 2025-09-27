#!/usr/bin/env python3
"""
Setup script for AI Voice Agent Tool
This script helps initialize the project and verify all dependencies
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

def check_node_version():
    """Check if Node.js is installed"""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Node.js {result.stdout.strip()} detected")
            return True
    except FileNotFoundError:
        pass
    print("❌ Node.js is required for the frontend")
    return False

def install_python_dependencies():
    """Install Python dependencies"""
    print("📦 Installing Python dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], check=True)
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install Python dependencies")
        return False

def setup_environment_file():
    """Create .env file from .env.example if it doesn't exist"""
    if not os.path.exists('.env'):
        if os.path.exists('.env.example'):
            with open('.env.example', 'r') as example:
                content = example.read()
            with open('.env', 'w') as env_file:
                env_file.write(content)
            print("✅ Created .env file from .env.example")
            print("⚠️  Please update .env with your actual API keys")
        else:
            print("❌ .env.example file not found")
            return False
    else:
        print("✅ .env file already exists")
    return True

def setup_frontend():
    """Setup React frontend"""
    frontend_dir = Path('frontend')
    if not frontend_dir.exists():
        print("❌ Frontend directory not found")
        return False
    
    os.chdir(frontend_dir)
    
    print("📦 Installing frontend dependencies...")
    try:
        subprocess.run(['npm', 'install'], check=True)
        print("✅ Frontend dependencies installed successfully")
        os.chdir('..')
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install frontend dependencies")
        os.chdir('..')
        return False

def verify_api_keys():
    """Check if required API keys are set"""
    required_keys = [
        'OPENAI_API_KEY',
        'RETELL_API_KEY', 
        'RETELL_AGENT_ID',
        'SUPABASE_URL',
        'SUPABASE_KEY'
    ]
    
    missing_keys = []
    
    if os.path.exists('.env'):
        with open('.env', 'r') as f:
            env_content = f.read()
        
        for key in required_keys:
            if f"{key}=your_" in env_content or f"{key}=" not in env_content:
                missing_keys.append(key)
    
    if missing_keys:
        print("⚠️  The following API keys need to be configured in .env:")
        for key in missing_keys:
            print(f"   - {key}")
        return False
    else:
        print("✅ All required API keys appear to be configured")
        return True

def create_start_scripts():
    """Create convenient start scripts"""
    
    # Backend start script
    backend_script = """@echo off
echo Starting AI Voice Agent Backend...
python app.py
"""
    with open('start_backend.bat', 'w') as f:
        f.write(backend_script)
    
    # Frontend start script  
    frontend_script = """@echo off
echo Starting AI Voice Agent Frontend...
cd frontend
npm start
"""
    with open('start_frontend.bat', 'w') as f:
        f.write(frontend_script)
    
    # Combined start script
    combined_script = """@echo off
echo Starting AI Voice Agent Tool...
echo.
echo Starting backend server...
start "Backend" cmd /k "python app.py"
timeout /t 3 /nobreak >nul
echo.
echo Starting frontend server...
start "Frontend" cmd /k "cd frontend && npm start"
echo.
echo Both servers are starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
"""
    with open('start_all.bat', 'w') as f:
        f.write(combined_script)
    
    print("✅ Created start scripts (start_backend.bat, start_frontend.bat, start_all.bat)")

def main():
    """Main setup function"""
    print("🚀 AI Voice Agent Tool Setup")
    print("=" * 40)
    
    success = True
    
    # Check prerequisites
    success &= check_python_version()
    success &= check_node_version()
    
    if not success:
        print("\n❌ Prerequisites not met. Please install required software.")
        return False
    
    # Setup environment
    success &= setup_environment_file()
    success &= install_python_dependencies()
    success &= setup_frontend()
    
    # Create convenience scripts
    create_start_scripts()
    
    # Final checks
    print("\n🔍 Final Verification")
    print("-" * 20)
    verify_api_keys()
    
    print("\n🎉 Setup Complete!")
    print("-" * 20)
    print("Next steps:")
    print("1. Configure your API keys in .env file")
    print("2. Set up your Supabase database using database_schema.sql")
    print("3. Run 'start_all.bat' to start both servers")
    print("4. Open http://localhost:3000 in your browser")
    
    return success

if __name__ == "__main__":
    main()
