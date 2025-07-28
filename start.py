#!/usr/bin/env python3
"""
Startup script for Bilingual Transcription System
Runs both backend and frontend servers
"""

import subprocess
import sys
import os
import time
import threading
import signal
import platform

def run_backend():
    """Run the Flask backend server"""
    print("🚀 Starting Flask backend server...")
    try:
        subprocess.run([sys.executable, "app.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Backend server stopped")
    except Exception as e:
        print(f"❌ Backend error: {e}")

def run_frontend():
    """Run the React frontend development server"""
    print("🎨 Starting React frontend server...")
    try:
        os.chdir("transcribing-system")
        if platform.system() == "Windows":
            subprocess.run(["npm", "run", "dev"], check=True)
        else:
            subprocess.run(["npm", "run", "dev"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Frontend server stopped")
    except Exception as e:
        print(f"❌ Frontend error: {e}")

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    # Check Python dependencies
    try:
        import flask
        import flask_cors
        print("✅ Python dependencies found")
    except ImportError:
        print("❌ Python dependencies missing. Run: pip install -r requirements.txt")
        return False
    
    # Check Node.js dependencies
    if not os.path.exists("transcribing-system/node_modules"):
        print("❌ Node.js dependencies missing. Run: cd transcribing-system && npm install")
        return False
    
    print("✅ All dependencies found")
    return True

def main():
    """Main startup function"""
    print("🎯 Bilingual Transcription System")
    print("=" * 40)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies and try again")
        sys.exit(1)
    
    print("\n📋 Starting servers...")
    print("Backend will run on: http://localhost:5000")
    print("Frontend will run on: http://localhost:5173")
    print("Press Ctrl+C to stop all servers")
    print("-" * 40)
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Wait a moment for backend to start
    time.sleep(2)
    
    # Start frontend
    try:
        run_frontend()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
    finally:
        print("👋 Goodbye!")

if __name__ == "__main__":
    main() 