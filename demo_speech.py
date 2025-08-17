#!/usr/bin/env python3
"""
Demo script for VBAIgame Speech System
Demonstrates speech-to-speech functionality without graphics
"""

import os
import sys
import time
import asyncio
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

class SpeechDemo:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.npc_voices = {
            "HR": "alloy",
            "CEO": "onyx"
        }
        
    def simulate_conversation(self, npc_role):
        """Simulate a conversation with an NPC"""
        print(f"\n🗣️  Starting conversation with {npc_role}...")
        
        # Get voice configuration
        voice = self.npc_voices.get(npc_role, "alloy")
        
        # System prompt based on NPC role
        if npc_role == "HR":
            system_prompt = """You are Sarah Chen, HR Director at Venture Builder AI. 
            You are warm, professional, and helpful. Keep responses concise (1-2 sentences)."""
        else:
            system_prompt = """You are Michael Chen, CEO of Venture Builder AI. 
            You are visionary, confident, and inspiring. Keep responses concise (1-2 sentences)."""
        
        conversation = [{"role": "system", "content": system_prompt}]
        
        # Initial greeting
        greeting = f"Hello! I'm {'Sarah' if npc_role == 'HR' else 'Michael'}, the {npc_role} of Venture Builder AI. How can I help you today?"
        print(f"🤖 {npc_role}: {greeting}")
        
        # Simulate speech output
        self.simulate_speech_output(greeting, voice)
        
        # Interactive conversation loop
        while True:
            try:
                # Get user input
                user_input = input("\n👤 You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print(f"🤖 {npc_role}: Goodbye! It was nice talking with you.")
                    break
                
                # Add user message to conversation
                conversation.append({"role": "user", "content": user_input})
                
                # Get AI response
                response = self.client.chat.completions.create(
                    model="gpt-4-0125-preview",
                    messages=conversation,
                    max_tokens=100,
                    temperature=0.7
                )
                
                ai_response = response.choices[0].message.content
                conversation.append({"role": "assistant", "content": ai_response})
                
                print(f"🤖 {npc_role}: {ai_response}")
                
                # Simulate speech output
                self.simulate_speech_output(ai_response, voice)
                
            except KeyboardInterrupt:
                print(f"\n🤖 {npc_role}: Goodbye! It was nice talking with you.")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                break
    
    def simulate_speech_output(self, text, voice):
        """Simulate speech output (without actually playing audio)"""
        print(f"🔊 [Speech Output] Converting to {voice} voice: '{text[:50]}{'...' if len(text) > 50 else ''}'")
        
        try:
            # Generate speech (but don't play it in demo)
            response = self.client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=text
            )
            
            # Save to file for demonstration
            filename = f"demo_speech_{voice}_{int(time.time())}.mp3"
            with open(filename, "wb") as f:
                f.write(response.content)
            
            print(f"💾 Speech saved as: {filename}")
            
        except Exception as e:
            print(f"⚠️  Speech generation failed: {e}")
    
    def test_speech_input(self):
        """Test speech input simulation"""
        print("\n🎤 Testing Speech Input Simulation...")
        print("(In the full game, this would use your microphone)")
        
        # Simulate speech input
        simulated_inputs = [
            "Hello, I'm interested in working here",
            "Tell me about the company culture",
            "What opportunities are available?",
            "Thank you for your time"
        ]
        
        for i, text in enumerate(simulated_inputs, 1):
            print(f"\n🎤 Simulated Speech Input {i}: '{text}'")
            time.sleep(1)  # Simulate processing time
    
    def run_demo(self):
        """Run the complete speech demo"""
        print("🎮 VBAIgame Speech System Demo")
        print("=" * 50)
        print("This demo shows the speech-to-speech functionality")
        print("without requiring the full 3D game interface.")
        print("\nAvailable NPCs: HR, CEO")
        print("Commands: 'quit', 'exit', 'bye' to end conversation")
        
        # Test speech input
        self.test_speech_input()
        
        # Choose NPC
        while True:
            npc_choice = input("\n🤖 Choose NPC to talk with (HR/CEO): ").strip().upper()
            if npc_choice in ["HR", "CEO"]:
                break
            print("Please choose 'HR' or 'CEO'")
        
        # Start conversation
        self.simulate_conversation(npc_choice)
        
        print("\n🎉 Demo completed!")
        print("In the full game, you would:")
        print("- Walk around the 3D office environment")
        print("- Approach NPCs to start conversations")
        print("- Use voice input with the V key")
        print("- Hear NPC responses in their unique voices")

def main():
    """Main demo function"""
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ OPENAI_API_KEY not found in .env file")
        return False
    
    try:
        demo = SpeechDemo()
        demo.run_demo()
        return True
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
