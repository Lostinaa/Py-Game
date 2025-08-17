#!/usr/bin/env python3
"""
Setup script for VBAIgame Speech-to-Speech Integration
"""

import os
import sys
from pathlib import Path

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_path = Path('.env')
    
    if env_path.exists():
        print("✅ .env file already exists")
        return True
    
    print("📝 Creating .env file...")
    print("Please enter your OpenAI API key:")
    print("(Get it from: https://platform.openai.com/api-keys)")
    
    api_key = input("OPENAI_API_KEY: ").strip()
    
    if not api_key:
        print("❌ API key is required")
        return False
    
    if not api_key.startswith('sk-'):
        print("⚠️  Warning: API key should start with 'sk-'")
    
    # Create .env file
    with open('.env', 'w') as f:
        f.write(f"OPENAI_API_KEY={api_key}\n")
        f.write("# Speech settings\n")
        f.write("SPEECH_ENABLED=true\n")
        f.write("SPEECH_MODE=both\n")
    
    print("✅ .env file created successfully")
    return True

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'openai', 'pygame', 'sounddevice', 'numpy', 
        'websockets', 'pyaudio', 'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies installed")
    return True

def main():
    """Main setup function"""
    print("🚀 VBAIgame Speech-to-Speech Setup")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        return False
    
    # Create .env file
    if not create_env_file():
        return False
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Test the speech system: python test_speech.py")
    print("2. Generate textures: python texture_generator.py")
    print("3. Run the game: python app.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



