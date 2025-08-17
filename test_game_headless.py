#!/usr/bin/env python3
"""
Headless test script for VBAIgame speech system
Tests the dialogue and speech functionality without graphics
"""

import os
import sys
import time
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

def test_openai_apis():
    """Test OpenAI APIs"""
    print("🧪 Testing OpenAI APIs...")
    
    try:
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Test chat completion
        response = client.chat.completions.create(
            model="gpt-4-0125-preview",
            messages=[{"role": "user", "content": "Say hello"}],
            max_tokens=10
        )
        print(f"✅ Chat API: {response.choices[0].message.content}")
        
        # Test TTS
        tts_response = client.audio.speech.create(
            model="tts-1",
            voice="alloy",
            input="Hello, this is a test of the text-to-speech system."
        )
        print("✅ TTS API: Working")
        
        # Test Whisper (if we have an audio file)
        if os.path.exists("test_audio.mp3"):
            with open("test_audio.mp3", "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
            print(f"✅ Whisper API: {transcript.text}")
        
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API test failed: {e}")
        return False

def test_dialogue_system():
    """Test the dialogue system without graphics"""
    print("\n🧪 Testing Dialogue System...")
    
    try:
        # Import the dialogue system
        sys.path.append('.')
        from speech_system import SpeechSystem
        
        # Test speech system initialization
        speech_system = SpeechSystem()
        print("✅ Speech system initialized")
        
        # Test voice configurations
        print(f"✅ HR voice: {speech_system.voice_configs['HR']['voice']}")
        print(f"✅ CEO voice: {speech_system.voice_configs['CEO']['voice']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Dialogue system test failed: {e}")
        return False

def test_conversation_flow():
    """Test conversation flow simulation"""
    print("\n🧪 Testing Conversation Flow...")
    
    try:
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Simulate HR conversation
        hr_system_prompt = """You are Sarah Chen, HR Director at Venture Builder AI. 
        Keep responses concise and professional."""
        
        conversation = [
            {"role": "system", "content": hr_system_prompt},
            {"role": "user", "content": "Hello, I'm interested in working here"}
        ]
        
        response = client.chat.completions.create(
            model="gpt-4-0125-preview",
            messages=conversation,
            max_tokens=100
        )
        
        hr_response = response.choices[0].message.content
        print(f"✅ HR Response: {hr_response}")
        
        # Simulate CEO conversation
        ceo_system_prompt = """You are Michael Chen, CEO of Venture Builder AI. 
        Keep responses visionary and confident."""
        
        conversation = [
            {"role": "system", "content": ceo_system_prompt},
            {"role": "user", "content": "Tell me about your company"}
        ]
        
        response = client.chat.completions.create(
            model="gpt-4-0125-preview",
            messages=conversation,
            max_tokens=100
        )
        
        ceo_response = response.choices[0].message.content
        print(f"✅ CEO Response: {ceo_response}")
        
        return True
        
    except Exception as e:
        print(f"❌ Conversation flow test failed: {e}")
        return False

def main():
    """Run all headless tests"""
    print("🎮 VBAIgame Headless Test Suite")
    print("=" * 50)
    
    # Check if API key is set
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ OPENAI_API_KEY not found in .env file")
        return False
    
    # Run tests
    tests = [
        ("OpenAI APIs", test_openai_apis),
        ("Dialogue System", test_dialogue_system),
        ("Conversation Flow", test_conversation_flow)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! The speech system is ready.")
        print("\nTo run the full game with graphics:")
        print("1. Make sure you have a display available")
        print("2. Run: python app.py")
        print("\nSpeech Controls:")
        print("- V: Voice input during dialogue")
        print("- Ctrl+V: Toggle modes (Text/Speech/Both)")
        print("- Shift+Q: Exit dialogue")
        return True
    else:
        print(f"\n⚠️  {total - passed} tests failed. Check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



