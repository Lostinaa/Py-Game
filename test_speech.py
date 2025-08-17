#!/usr/bin/env python3
"""
Test script for speech-to-speech integration
"""

import os
import sys
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

def test_openai_connection():
    """Test OpenAI API connection"""
    try:
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Test chat completion
        response = client.chat.completions.create(
            model="gpt-4-0125-preview",
            messages=[{"role": "user", "content": "Say hello"}],
            max_tokens=10
        )
        print(f"✅ Chat completion test passed: {response.choices[0].message.content}")
        
        # Test TTS
        tts_response = client.audio.speech.create(
            model="tts-1",
            voice="alloy",
            input="Hello, this is a test of the text-to-speech system."
        )
        print("✅ TTS test passed")
        
        # Save test audio
        with open("test_audio.mp3", "wb") as f:
            f.write(tts_response.content)
        print("✅ Test audio saved as test_audio.mp3")
        
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API test failed: {e}")
        return False

def test_audio_dependencies():
    """Test audio processing dependencies"""
    try:
        import sounddevice as sd
        import numpy as np
        import wave
        import pygame
        
        print("✅ All audio dependencies imported successfully")
        
        # Test pygame mixer
        pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        print("✅ Pygame mixer initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Audio dependencies test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Speech-to-Speech Integration")
    print("=" * 50)
    
    # Check if API key is set
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ OPENAI_API_KEY not found in .env file")
        return False
    
    # Test OpenAI connection
    if not test_openai_connection():
        return False
    
    # Test audio dependencies
    if not test_audio_dependencies():
        return False
    
    print("\n🎉 All tests passed! Speech system is ready.")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



