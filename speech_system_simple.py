#!/usr/bin/env python3
"""
Simplified speech system for VBAIgame
"""

import os
import time
import wave
import numpy as np
import sounddevice as sd
from openai import OpenAI
import pygame
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SimpleSpeechSystem:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.is_listening = False
        self.sample_rate = 16000  # Use 16kHz for better compatibility
        self.chunk_size = 1024
        self.voice_configs = {
            "HR": {"voice": "nova", "model": "tts-1"},  # Female voice for Sarah
            "CEO": {"voice": "onyx", "model": "tts-1"}  # Male voice for Michael
        }
        self.current_npc = None
        self.speech_input_callback = None
        
        # Initialize pygame mixer for audio playback
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        except:
            print("[SimpleSpeechSystem] Pygame mixer initialization failed")
    
    def start_listening(self, npc_role):
        """Start listening for speech input"""
        if self.is_listening:
            return
            
        self.current_npc = npc_role
        self.is_listening = True
        print(f"[SimpleSpeechSystem] Started listening for {npc_role}")
        
        # Start recording in a simple way
        self._record_audio()
    
    def stop_listening(self):
        """Stop listening for speech input"""
        self.is_listening = False
        print("[SimpleSpeechSystem] Stopped listening")
    
    def _record_audio(self):
        """Record audio for a fixed duration"""
        try:
            print("[SimpleSpeechSystem] Recording 3 seconds of audio...")
            
            # Record audio for 3 seconds (shorter for more responsive speech-to-speech)
            duration = 3  # seconds
            audio_data = sd.rec(int(duration * self.sample_rate), 
                               samplerate=self.sample_rate, 
                               channels=1, 
                               dtype=np.int16)
            
            print("[SimpleSpeechSystem] Recording... Speak now!")
            sd.wait()  # Wait until recording is finished
            
            # Process the recorded audio
            self._process_audio(audio_data)
            
        except Exception as e:
            print(f"[SimpleSpeechSystem] Recording error: {e}")
            self.is_listening = False
    
    def _process_audio(self, audio_data):
        """Process recorded audio and convert to text"""
        temp_filename = None
        try:
            print(f"[SimpleSpeechSystem] Processing audio of length: {len(audio_data)}")
            
            # Create temporary filename
            temp_filename = f"temp_speech_{int(time.time())}.wav"
            
            # Save audio to file
            with wave.open(temp_filename, 'wb') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(audio_data.tobytes())
            
            print(f"[SimpleSpeechSystem] Saved audio to {temp_filename}")
            
            # Convert to text using Whisper
            print("[SimpleSpeechSystem] Converting speech to text...")
            with open(temp_filename, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
            
            text = transcript.text.strip()
            print(f"[SimpleSpeechSystem] Whisper result: '{text}'")
            
            if text:
                print(f"[SimpleSpeechSystem] Speech detected: {text}")
                if self.speech_input_callback:
                    self.speech_input_callback(text)
            else:
                print("[SimpleSpeechSystem] No speech detected")
                
        except Exception as e:
            print(f"[SimpleSpeechSystem] Error processing audio: {e}")
        finally:
            # Clean up
            if temp_filename and os.path.exists(temp_filename):
                try:
                    os.remove(temp_filename)
                except:
                    pass
            
            self.is_listening = False
    
    def speak_response(self, text):
        """Convert text to speech and play it"""
        try:
            if not self.current_npc:
                return
                
            voice_config = self.voice_configs.get(self.current_npc, self.voice_configs["HR"])
            
            print(f"[SimpleSpeechSystem] Converting text to speech: {text}")
            
            # Use OpenAI TTS
            response = self.client.audio.speech.create(
                model=voice_config["model"],
                voice=voice_config["voice"],
                input=text
            )
            
            # Save and play audio
            temp_filename = f"temp_response_{int(time.time())}.mp3"
            with open(temp_filename, 'wb') as f:
                f.write(response.content)
            
            # Play audio
            try:
                sound = pygame.mixer.Sound(temp_filename)
                sound.play()
                print(f"[SimpleSpeechSystem] Playing response: {temp_filename}")
                
                # Clean up after playing
                time.sleep(3)  # Wait for audio to finish
                if os.path.exists(temp_filename):
                    os.remove(temp_filename)
                    
            except Exception as e:
                print(f"[SimpleSpeechSystem] Error playing audio: {e}")
                
        except Exception as e:
            print(f"[SimpleSpeechSystem] Error in text-to-speech: {e}")

class SimpleVoiceDetector:
    """Simple voice activity detector"""
    
    def __init__(self, threshold=0.01):
        self.threshold = threshold
    
    def detect_voice(self, audio_data):
        """Simple voice detection based on RMS"""
        try:
            rms = np.sqrt(np.mean(np.square(audio_data)))
            return rms > self.threshold
        except:
            return False
