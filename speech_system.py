import asyncio
import json
import threading
import time
import wave
import numpy as np
import sounddevice as sd
import websockets
from openai import OpenAI
import pygame
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SpeechSystem:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.websocket = None
        self.is_listening = False
        self.is_speaking = False
        self.audio_thread = None
        self.voice_configs = {
            "HR": {
                "voice": "nova",
                "model": "tts-1",
                "speed": 1.0,
                "tone": "professional",
                "accent": "neutral"
            },
            "CEO": {
                "voice": "onyx",
                "model": "tts-1",
                "speed": 1.0,
                "tone": "authoritative",
                "accent": "neutral"
            }
        }
        self.current_npc = None
        self.interruption_detected = False
        self.audio_queue = asyncio.Queue()
        self.sample_rate = 48000  # Use 48kHz to match microphone capabilities
        self.chunk_size = 1024
        self.voice_detector = VoiceActivityDetector()
        
        # Initialize pygame mixer for audio playback
        pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        
    async def connect_realtime_api(self, npc_role):
        """Connect to OpenAI's Realtime API via WebSocket"""
        try:
            # Get the voice configuration for the NPC
            voice_config = self.voice_configs.get(npc_role, self.voice_configs["HR"])
            
            # For now, we'll use the standard OpenAI API since Realtime API might not be available
            # This is a fallback implementation
            print(f"[SpeechSystem] Using standard OpenAI API for {npc_role}")
            
            # Test the connection by making a simple API call
            test_response = self.client.chat.completions.create(
                model="gpt-4-0125-preview",
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10
            )
            
            print(f"[SpeechSystem] API connection test successful for {npc_role}")
            return True
            
        except Exception as e:
            print(f"[SpeechSystem] Error connecting to OpenAI API: {e}")
            return False
    
    def start_listening(self, npc_role):
        """Start listening for speech input"""
        if self.is_listening:
            return
            
        self.current_npc = npc_role
        self.is_listening = True
        self.interruption_detected = False
        
        # Start audio thread
        self.audio_thread = threading.Thread(target=self._audio_loop)
        self.audio_thread.daemon = True
        self.audio_thread.start()
        
        print(f"[SpeechSystem] Started listening for {npc_role}")
    
    def stop_listening(self):
        """Stop listening for speech input"""
        self.is_listening = False
        if self.audio_thread:
            self.audio_thread.join(timeout=1.0)
        print("[SpeechSystem] Stopped listening")
    
    def _audio_loop(self):
        """Main audio processing loop"""
        try:
            # Use default microphone device
            try:
                with sd.InputStream(samplerate=self.sample_rate, channels=1, 
                                  dtype=np.int16, blocksize=self.chunk_size) as stream:
                    print("[SpeechSystem] Using default microphone")
                    self._process_audio_stream(stream)
            except Exception as e:
                print(f"[SpeechSystem] Microphone initialization failed: {e}")
                print("[SpeechSystem] Speech input will be disabled")
                self.is_listening = False
                        
        except Exception as e:
            print(f"[SpeechSystem] Audio loop error: {e}")

    def _process_audio_stream(self, stream):
        """Process audio from the given stream"""
        audio_buffer = []
        is_recording = False
        recording_start = 0
        
        while self.is_listening:
            try:
                # Read audio data
                audio_data, overflowed = stream.read(self.chunk_size)
                
                if overflowed:
                    print("[SpeechSystem] Audio buffer overflow")
                    continue
                
                # Detect voice activity
                voice_detected = self.voice_detector.detect_voice(audio_data)
                
                if voice_detected:
                    if not is_recording:
                        # Start recording
                        is_recording = True
                        recording_start = time.time()
                        audio_buffer = []
                        print("[SpeechSystem] Started recording speech")
                    
                    # Add to buffer
                    audio_buffer.append(audio_data.copy())
                else:
                    if is_recording:
                        # Check if we've been recording long enough
                        recording_duration = time.time() - recording_start
                        if recording_duration >= 0.5:  # At least 0.5 seconds
                            print(f"[SpeechSystem] Finished recording ({recording_duration:.2f}s)")
                            # Process the recorded audio
                            self._process_recorded_audio(audio_buffer)
                        
                        # Reset recording state
                        is_recording = False
                        audio_buffer = []
                    
            except Exception as e:
                print(f"[SpeechSystem] Audio read error: {e}")
                break

    def _process_recorded_audio(self, audio_buffer):
        """Process recorded audio buffer and convert to text"""
        temp_filename = None
        try:
            print(f"[SpeechSystem] Processing {len(audio_buffer)} audio chunks...")
            
            # Create a unique temporary filename
            temp_filename = f"temp_speech_input_{int(time.time())}.wav"
            
            # Ensure we have audio data
            if not audio_buffer:
                print("[SpeechSystem] No audio data in buffer")
                return
                
            # Combine all audio chunks
            combined_audio = np.concatenate(audio_buffer)
            print(f"[SpeechSystem] Combined audio length: {len(combined_audio)} samples")
            
            # Save combined audio data to temporary file
            with wave.open(temp_filename, 'wb') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(combined_audio.tobytes())
            
            print(f"[SpeechSystem] Saved audio to {temp_filename}")
            
            # Use OpenAI Whisper API to convert speech to text
            print("[SpeechSystem] Sending to Whisper API...")
            with open(temp_filename, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
            
            print(f"[SpeechSystem] Whisper response: {transcript.text}")
            
            # Process the transcribed text
            if transcript.text.strip():
                print(f"[SpeechSystem] Speech input: {transcript.text}")
                # This will be handled by the dialogue system
                self._on_speech_input(transcript.text)
            else:
                print("[SpeechSystem] No speech detected in audio")
                
        except Exception as e:
            print(f"[SpeechSystem] Error processing recorded audio: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Always clean up temporary file
            if temp_filename and os.path.exists(temp_filename):
                try:
                    os.remove(temp_filename)
                    print(f"[SpeechSystem] Cleaned up temp file: {temp_filename}")
                except Exception as e:
                    print(f"[SpeechSystem] Error cleaning up temp file: {e}")

    def _on_speech_input(self, text):
        """Callback for when speech input is received"""
        # This will be set by the dialogue system
        if hasattr(self, 'speech_input_callback'):
            self.speech_input_callback(text)
    
    async def _send_audio_chunk(self, audio_data):
        """Send audio chunk to WebSocket"""
        try:
            # Convert audio data to bytes
            audio_bytes = audio_data.tobytes()
            
            # Send audio message
            message = {
                "type": "audio",
                "data": audio_bytes.hex()  # Convert to hex string for JSON
            }
            await self.websocket.send(json.dumps(message))
            
        except Exception as e:
            print(f"[SpeechSystem] Error sending audio chunk: {e}")
    
    async def process_speech_response(self, text_response):
        """Process text response and convert to speech"""
        try:
            # Get voice configuration for current NPC
            voice_config = self.voice_configs.get(self.current_npc, self.voice_configs["HR"])
            
            # Use OpenAI TTS API to convert text to speech
            response = self.client.audio.speech.create(
                model=voice_config["model"],
                voice=voice_config["voice"],
                input=text_response
            )
            
            # Get the audio data
            audio_bytes = response.content
            
            # Play the audio
            self._play_audio(audio_bytes)
            
        except Exception as e:
            print(f"[SpeechSystem] Error processing speech response: {e}")
    
    def _play_audio(self, audio_bytes):
        """Play audio using pygame mixer"""
        temp_filename = None
        try:
            # Create a unique temporary filename
            temp_filename = f"temp_audio_{int(time.time())}.mp3"
            
            # Ensure audio data is valid
            if audio_bytes is None or len(audio_bytes) == 0:
                print("[SpeechSystem] Invalid audio data received")
                return
            
            with open(temp_filename, 'wb') as f:
                f.write(audio_bytes)
            
            # Load and play the audio
            sound = pygame.mixer.Sound(temp_filename)
            sound.play()
            
            print(f"[SpeechSystem] Playing audio: {temp_filename}")
            
            # Clean up temporary file after a delay
            def cleanup():
                time.sleep(3)  # Wait for audio to finish
                try:
                    if os.path.exists(temp_filename):
                        os.remove(temp_filename)
                        print(f"[SpeechSystem] Cleaned up: {temp_filename}")
                except Exception as e:
                    print(f"[SpeechSystem] Error cleaning up audio file: {e}")
            
            cleanup_thread = threading.Thread(target=cleanup)
            cleanup_thread.daemon = True
            cleanup_thread.start()
            
        except Exception as e:
            print(f"[SpeechSystem] Error playing audio: {e}")
    
    def detect_interruption(self):
        """Detect if user is interrupting the NPC"""
        # Simple interruption detection based on audio level
        # This can be enhanced with more sophisticated voice activity detection
        return self.interruption_detected
    
    def stop_speaking(self):
        """Stop current speech playback"""
        pygame.mixer.stop()
        self.is_speaking = False
        print("[SpeechSystem] Stopped speaking")
    
    async def close_connection(self):
        """Close WebSocket connection"""
        if self.websocket and not self.websocket.closed:
            await self.websocket.close()
            print("[SpeechSystem] Closed WebSocket connection")

class VoiceActivityDetector:
    """Simple voice activity detector for interruption handling"""
    
    def __init__(self, threshold=0.0001, silence_duration=0.3):
        self.threshold = threshold
        self.silence_duration = silence_duration
        self.last_voice_time = 0
        self.is_speaking = False
    
    def detect_voice(self, audio_data):
        """Detect if there's voice activity in the audio data"""
        try:
            # Calculate RMS (Root Mean Square) of audio data
            rms = np.sqrt(np.mean(np.square(audio_data)))
            
            # Handle NaN values
            if np.isnan(rms):
                rms = 0.0
            
            # Debug: print RMS occasionally
            if time.time() % 5 < 0.1:  # Print every ~5 seconds
                print(f"[VoiceDetector] RMS: {rms:.6f}, Threshold: {self.threshold:.6f}")
            
            if rms > self.threshold:
                self.last_voice_time = time.time()
                if not self.is_speaking:
                    self.is_speaking = True
                    print(f"[VoiceDetector] Voice detected! RMS: {rms:.6f}")
                    return True
            else:
                # Check if silence duration has passed
                if time.time() - self.last_voice_time > self.silence_duration:
                    if self.is_speaking:
                        print("[VoiceDetector] Voice ended")
                    self.is_speaking = False
            
            return False
        except Exception as e:
            print(f"[VoiceDetector] Error in voice detection: {e}")
            return False
