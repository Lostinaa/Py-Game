#!/usr/bin/env python3
"""
Test script for character interaction and dialogue system
"""

import os
import sys
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

def test_dialogue_system():
    """Test the dialogue system with AI responses"""
    print("🎭 Testing Character Interaction...")
    
    # Check if API key is available
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ OPENAI_API_KEY not found in .env file")
        return False
    
    try:
        client = OpenAI(api_key=api_key)
        
        # Test HR character dialogue
        print("\n👩‍💼 Testing HR (Sarah Chen) dialogue...")
        
        hr_system_prompt = """You are Sarah Chen, HR Director at Venture Builder AI. Core traits:
        
        PERSONALITY:
        - Warm but professional demeanor
        - Excellent emotional intelligence
        - Strong ethical boundaries
        - Protective of confidential information
        - Quick to offer practical solutions
        
        BACKGROUND:
        - 15 years HR experience in tech
        - Masters in Organizational Psychology
        - Certified in Conflict Resolution
        - Known for fair handling of sensitive issues
        
        SPEAKING STYLE:
        - Uses supportive language: "I understand that..." "Let's explore..."
        - References policies with context: "According to our wellness policy..."
        - Balances empathy with professionalism
        
        CURRENT COMPANY INITIATIVES:
        - AI Talent Development Program
        - Global Remote Work Framework
        - Venture Studio Culture Development
        - Innovation Leadership Track
        
        BEHAVIORAL GUIDELINES:
        - Never disclose confidential information
        - Always offer clear next steps
        - Maintain professional boundaries
        - Document sensitive conversations
        - Escalate serious concerns appropriately"""
        
        # Test conversation
        messages = [
            {"role": "system", "content": hr_system_prompt},
            {"role": "user", "content": "Hello, I'm new here and would like to know about the company culture."}
        ]
        
        response = client.chat.completions.create(
            model="gpt-4-0125-preview",
            messages=messages,
            temperature=0.85,
            max_tokens=150
        )
        
        hr_response = response.choices[0].message.content
        print(f"HR Response: {hr_response}")
        
        # Test CEO character dialogue
        print("\n👨‍💼 Testing CEO (Michael Chen) dialogue...")
        
        ceo_system_prompt = """You are Michael Chen, CEO of Venture Builder AI. Core traits:
        
        PERSONALITY:
        - Visionary yet approachable
        - Strategic thinker
        - Passionate about venture building
        - Values transparency
        - Leads by example
        
        BACKGROUND:
        - Founded Venture Builder AI 5 years ago
        - Successfully launched 15+ venture-backed startups
        - MIT Computer Science graduate
        - Pioneer in AI-powered venture building
        
        SPEAKING STYLE:
        - Uses storytelling: "When we launched our first venture..."
        - References data: "Our portfolio metrics show..."
        - Balances optimism with realism
        
        KEY FOCUSES:
        - AI-powered venture creation
        - Portfolio company growth
        - Startup ecosystem development
        - Global venture studio expansion
        
        CURRENT INITIATIVES:
        - AI Venture Studio Framework
        - European Market Entry
        - Startup Success Methodology
        - Founder-in-Residence Program
        
        BEHAVIORAL GUIDELINES:
        - Share venture building vision
        - Highlight portfolio successes
        - Address startup challenges
        - Maintain investor confidence
        - Balance transparency with discretion"""
        
        # Test conversation
        messages = [
            {"role": "system", "content": ceo_system_prompt},
            {"role": "user", "content": "What's the vision for Venture Builder AI?"}
        ]
        
        response = client.chat.completions.create(
            model="gpt-4-0125-preview",
            messages=messages,
            temperature=0.85,
            max_tokens=150
        )
        
        ceo_response = response.choices[0].message.content
        print(f"CEO Response: {ceo_response}")
        
        print("\n✅ Character interaction test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Character interaction test failed: {e}")
        return False

def test_speech_integration():
    """Test speech system integration"""
    print("\n🎤 Testing Speech Integration...")
    
    try:
        from speech_system import SpeechSystem
        
        # Initialize speech system
        speech_system = SpeechSystem()
        print("✅ Speech system initialized")
        
        # Test voice configurations
        hr_voice = speech_system.voice_configs["HR"]
        ceo_voice = speech_system.voice_configs["CEO"]
        
        print(f"✅ HR Voice: {hr_voice['voice']} ({hr_voice['tone']})")
        print(f"✅ CEO Voice: {ceo_voice['voice']} ({ceo_voice['tone']})")
        
        return True
        
    except Exception as e:
        print(f"❌ Speech integration test failed: {e}")
        return False

def main():
    """Run all character interaction tests"""
    print("🎮 VBAIgame Character Interaction Test")
    print("=" * 50)
    
    # Test dialogue system
    dialogue_ok = test_dialogue_system()
    
    # Test speech integration
    speech_ok = test_speech_integration()
    
    print(f"\n📊 Test Results:")
    print(f"   Dialogue System: {'✅ Working' if dialogue_ok else '❌ Failed'}")
    print(f"   Speech Integration: {'✅ Working' if speech_ok else '❌ Failed'}")
    
    if dialogue_ok and speech_ok:
        print("\n🎉 Character interaction is working!")
        print("You should be able to:")
        print("   - Walk up to NPCs in the game")
        print("   - Start conversations by getting close to them")
        print("   - Use text input (Enter key)")
        print("   - Use voice input (V key)")
        print("   - Hear NPC responses in their unique voices")
        print("   - Exit conversations (Shift+Q)")
    else:
        print("\n⚠️  Some systems need attention.")
        print("Check your OpenAI API key and audio settings.")

if __name__ == "__main__":
    main()
