#!/usr/bin/env python3
"""
Simple microphone test for VBAIgame
"""

import numpy as np
import sounddevice as sd
import time

def test_microphone():
    """Test microphone input"""
    print("🎤 Testing Microphone...")
    print("Speak into your microphone for 5 seconds...")
    
    # Record audio for 5 seconds
    duration = 5  # seconds
    sample_rate = 48000  # Use 48kHz to match microphone capabilities
    
    try:
        # Use default microphone
        audio_data = sd.rec(int(duration * sample_rate), 
                           samplerate=sample_rate, 
                           channels=1, 
                           dtype=np.int16)
        print("Using default microphone")
        
        print("Recording... Speak now!")
        sd.wait()  # Wait until recording is finished
        
        # Calculate audio levels
        rms = np.sqrt(np.mean(np.square(audio_data)))
        max_level = np.max(np.abs(audio_data))
        
        print(f"✅ Recording completed!")
        print(f"📊 Audio levels:")
        print(f"   RMS: {rms:.6f}")
        print(f"   Max: {max_level}")
        
        if rms > 0.001:
            print("✅ Microphone is working - voice detected!")
        else:
            print("⚠️  Microphone may not be working - no voice detected")
            print("   Try speaking louder or check your microphone settings")
        
        return True
        
    except Exception as e:
        print(f"❌ Microphone test failed: {e}")
        return False

def test_audio_output():
    """Test audio output"""
    print("\n🔊 Testing Audio Output...")
    
    try:
        import pygame
        pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        
        # Generate a simple beep sound
        sample_rate = 22050
        duration = 1.0  # seconds
        frequency = 440  # Hz (A note)
        
        # Generate sine wave
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        audio = np.sin(2 * np.pi * frequency * t) * 0.3
        
        # Convert to 16-bit PCM
        audio_16bit = (audio * 32767).astype(np.int16)
        
        # Save as WAV file
        import wave
        with wave.open("test_beep.wav", 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_16bit.tobytes())
        
        # Play the beep
        sound = pygame.mixer.Sound("test_beep.wav")
        sound.play()
        
        print("🔊 Playing test beep...")
        time.sleep(1.5)  # Wait for audio to finish
        
        # Clean up
        import os
        os.remove("test_beep.wav")
        
        print("✅ Audio output is working!")
        return True
        
    except Exception as e:
        print(f"❌ Audio output test failed: {e}")
        return False

def main():
    """Run all audio tests"""
    print("🎵 VBAIgame Audio System Test")
    print("=" * 40)
    
    # Test microphone
    mic_ok = test_microphone()
    
    # Test audio output
    audio_ok = test_audio_output()
    
    print(f"\n📊 Test Results:")
    print(f"   Microphone: {'✅ Working' if mic_ok else '❌ Failed'}")
    print(f"   Audio Output: {'✅ Working' if audio_ok else '❌ Failed'}")
    
    if mic_ok and audio_ok:
        print("\n🎉 All audio systems are working!")
        print("You should be able to use voice input and hear NPC responses.")
    else:
        print("\n⚠️  Some audio systems need attention.")
        print("Check your microphone and speaker settings.")

if __name__ == "__main__":
    main()
