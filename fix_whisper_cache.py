#!/usr/bin/env python3
"""
Fix Whisper cache issues and test model loading
"""

import os
import shutil
import sys
import traceback

def clear_whisper_cache():
    """Clear the Whisper cache directory"""
    try:
        import whisper
        cache_dir = os.path.expanduser('~/.cache/whisper')
        
        if os.path.exists(cache_dir):
            print(f"Clearing Whisper cache: {cache_dir}")
            shutil.rmtree(cache_dir)
            print("✅ Whisper cache cleared successfully")
        else:
            print("✅ Whisper cache directory doesn't exist")
            
        return True
    except Exception as e:
        print(f"❌ Failed to clear cache: {e}")
        return False

def test_whisper_models():
    """Test loading different Whisper models"""
    try:
        import whisper
        print("Testing Whisper model loading...")
        
        # Test tiny model first (smallest)
        print("Loading tiny model...")
        tiny_model = whisper.load_model("tiny")
        print("✅ Tiny model loaded successfully")
        
        # Test medium model
        print("Loading medium model...")
        medium_model = whisper.load_model("medium")
        print("✅ Medium model loaded successfully")
        
        # Test large model (largest)
        print("Loading large model...")
        large_model = whisper.load_model("large")
        print("✅ Large model loaded successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Whisper model loading failed: {e}")
        traceback.print_exc()
        return False

def test_transcription_engine():
    """Test the transcription engine with different model sizes"""
    try:
        sys.path.append('.')
        from bilingual_transcriber_gui import TranscriptionEngine
        
        print("\nTesting TranscriptionEngine with different models...")
        
        # Test with tiny model
        print("Testing with tiny model...")
        engine_tiny = TranscriptionEngine(model_size="tiny")
        print("✅ Tiny model engine created successfully")
        
        # Test with medium model
        print("Testing with medium model...")
        engine_medium = TranscriptionEngine(model_size="medium")
        print("✅ Medium model engine created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ TranscriptionEngine test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Main function to fix Whisper issues"""
    print("🔧 Whisper Cache Fix Script")
    print("=" * 40)
    
    # Step 1: Clear cache
    if not clear_whisper_cache():
        print("❌ Failed to clear cache")
        return
    
    # Step 2: Test model loading
    if not test_whisper_models():
        print("❌ Model loading test failed")
        return
    
    # Step 3: Test transcription engine
    if not test_transcription_engine():
        print("❌ Transcription engine test failed")
        return
    
    print("\n" + "=" * 40)
    print("🎉 All tests passed! Whisper should now work correctly.")
    print("✅ Cache cleared successfully")
    print("✅ Models downloaded and loaded successfully")
    print("✅ Transcription engine working correctly")

if __name__ == "__main__":
    main() 