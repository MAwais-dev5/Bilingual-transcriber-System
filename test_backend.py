#!/usr/bin/env python3
"""
Test script for the Flask backend
"""

import requests
import json
import time

def test_backend():
    """Test the backend API endpoints"""
    base_url = "http://localhost:5000/api"
    
    print("🧪 Testing Bilingual Transcription System Backend")
    print("=" * 50)
    
    # Test health check
    print("\n1. Testing health check...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Health check failed: {e}")
        return False
    
    # Test initialization
    print("\n2. Testing system initialization...")
    try:
        response = requests.post(f"{base_url}/initialize", timeout=30)
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ System initialization successful")
            else:
                print(f"⚠️  System initialization warning: {result.get('message')}")
        else:
            print(f"❌ System initialization failed: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ System initialization failed: {e}")
    
    # Test progress endpoint
    print("\n3. Testing progress endpoint...")
    try:
        response = requests.get(f"{base_url}/progress", timeout=5)
        if response.status_code == 200:
            print("✅ Progress endpoint working")
            print(f"   Messages: {len(response.json().get('messages', []))}")
        else:
            print(f"❌ Progress endpoint failed: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Progress endpoint failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Backend test completed!")
    print("\nTo test the full system:")
    print("1. Start the frontend: cd transcribing-system && npm run dev")
    print("2. Open http://localhost:5173 in your browser")
    print("3. Upload an audio/video file and test transcription")
    
    return True

if __name__ == "__main__":
    test_backend() 