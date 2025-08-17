#!/usr/bin/env python3
"""
Test script for simplified speech system
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_speech_system():
    """Test the simplified speech system"""
    print("🎤 Testing Simplified Speech System")
    print("=" * 50)
    
    # Check if API key is available
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ OPENAI_API_KEY not found in .env file")
        return False
    
    try:
        from speech_system_simple import SimpleSpeechSystem
        
        # Initialize speech system
        speech_system = SimpleSpeechSystem()
        print("✅ Speech system initialized")
        
        # Test voice configurations
        hr_voice = speech_system.voice_configs["HR"]
        ceo_voice = speech_system.voice_configs["CEO"]
        
        print(f"✅ HR Voice: {hr_voice['voice']}")
        print(f"✅ CEO Voice: {ceo_voice['voice']}")
        
        # Test speech input callback
        def test_callback(text):
            print(f"🎯 Speech input received: '{text}'")
        
        speech_system.speech_input_callback = test_callback
        
        print("\n🎤 Starting speech recording test...")
        print("Speak something when prompted!")
        
        # Test speech recording
        speech_system.start_listening("HR")
        
        return True
        
    except Exception as e:
        print(f"❌ Speech system test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run speech system test"""
    success = test_speech_system()
    
    if success:
        print("\n🎉 Speech system test completed!")
    else:
        print("\n❌ Speech system test failed!")
    
    return success

if __name__ == "__main__":
    main()
