#!/usr/bin/env python3
"""
Test script for the Sesame TTS handler
"""

import json
import base64
import numpy as np
import torch
import torchaudio
from handler import handler

def create_test_audio():
    """Create a simple test audio file"""
    # Generate a simple sine wave
    sample_rate = 22050
    duration = 2.0
    frequency = 440.0  # A4 note
    
    t = torch.linspace(0, duration, int(sample_rate * duration))
    audio = torch.sin(2 * torch.pi * frequency * t).unsqueeze(0)
    
    # Convert to bytes
    with torchaudio.io.AudioBackend() as backend:
        # Save to temporary bytes
        import io
        buffer = io.BytesIO()
        torchaudio.save(buffer, audio, sample_rate, format="wav")
        return buffer.getvalue()

def test_handler():
    """Test the handler function"""
    print("Testing Sesame TTS Handler...")
    
    # Create test audio
    test_audio_bytes = create_test_audio()
    test_audio_b64 = base64.b64encode(test_audio_bytes).decode('utf-8')
    
    # Create test event
    test_event = {
        "input": {
            "text": "Hello, this is a test of the Sesame TTS system.",
            "reference_audio": test_audio_b64,
            "reference_text": "This is the reference text for voice cloning."
        }
    }
    
    print("Input text:", test_event["input"]["text"])
    print("Reference audio size:", len(test_audio_bytes), "bytes")
    
    # Call handler
    try:
        result = handler(test_event)
        print("\nHandler result:")
        print(json.dumps(result, indent=2))
        
        if result.get("success"):
            print("\n✅ Test passed! Audio generated successfully.")
            
            # Save the generated audio for verification
            if "audio" in result:
                generated_audio_bytes = base64.b64decode(result["audio"])
                with open("test_output.wav", "wb") as f:
                    f.write(generated_audio_bytes)
                print("Generated audio saved as 'test_output.wav'")
        else:
            print(f"\n❌ Test failed: {result.get('error')}")
            
    except Exception as e:
        print(f"\n❌ Test failed with exception: {e}")

if __name__ == "__main__":
    test_handler()
