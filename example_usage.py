#!/usr/bin/env python3
"""
Example usage of the Sesame TTS API endpoint
"""

import requests
import base64
import json
import torch
import torchaudio
import numpy as np

def create_sample_audio():
    """Create a sample reference audio file"""
    # Generate a simple sine wave as reference audio
    sample_rate = 22050
    duration = 2.0
    frequency = 440.0  # A4 note
    
    t = torch.linspace(0, duration, int(sample_rate * duration))
    audio = torch.sin(2 * torch.pi * frequency * t).unsqueeze(0)
    
    # Save to bytes
    buffer = torchaudio.io.AudioBackend()
    import io
    buffer = io.BytesIO()
    torchaudio.save(buffer, audio, sample_rate, format="wav")
    return buffer.getvalue()

def test_api_endpoint(endpoint_url: str):
    """Test the API endpoint"""
    print(f"Testing endpoint: {endpoint_url}")
    
    # Create sample reference audio
    reference_audio_bytes = create_sample_audio()
    reference_audio_b64 = base64.b64encode(reference_audio_bytes).decode('utf-8')
    
    # Prepare the request
    payload = {
        "input": {
            "text": "Hello, this is a test of the Sesame TTS system. The voice should match the reference audio.",
            "reference_audio": reference_audio_b64,
            "reference_text": "This is the reference text for voice cloning."
        }
    }
    
    print("Sending request...")
    print(f"Text: {payload['input']['text']}")
    print(f"Reference audio size: {len(reference_audio_bytes)} bytes")
    
    try:
        # Make the request
        response = requests.post(endpoint_url, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get("success"):
                print("✅ Success! Audio generated.")
                
                # Save the generated audio
                if "audio" in result:
                    generated_audio_bytes = base64.b64decode(result["audio"])
                    with open("generated_audio.wav", "wb") as f:
                        f.write(generated_audio_bytes)
                    print("Generated audio saved as 'generated_audio.wav'")
                else:
                    print("No audio data in response")
            else:
                print(f"❌ API Error: {result.get('error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out. The model might be loading...")
    except requests.exceptions.ConnectionError:
        print("❌ Connection error. Check your endpoint URL.")
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Main function"""
    print("Sesame TTS API Example")
    print("=" * 50)
    
    # Replace with your actual RunPod endpoint URL
    endpoint_url = input("Enter your RunPod endpoint URL: ").strip()
    
    if not endpoint_url:
        print("No endpoint URL provided. Exiting.")
        return
    
    if not endpoint_url.startswith("http"):
        endpoint_url = f"https://{endpoint_url}"
    
    test_api_endpoint(endpoint_url)

if __name__ == "__main__":
    main()
