# GitHub Setup Instructions

To push this repository to GitHub and use it with RunPod, follow these steps:

## 1. Create a GitHub Repository

1. Go to [GitHub.com](https://github.com) and sign in
2. Click the "+" icon in the top right corner
3. Select "New repository"
4. Name it: `sesame-tts-endpoint`
5. Make it **Public** (required for RunPod)
6. Don't initialize with README (we already have files)
7. Click "Create repository"

## 2. Push Your Code to GitHub

Run these commands in your terminal:

```bash
# Add the GitHub remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/sesame-tts-endpoint.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## 3. Deploy to RunPod

1. Go to [RunPod Serverless](https://runpod.io/serverless)
2. Sign in to your RunPod account
3. Click "Create Endpoint"
4. Select "GitHub Repository"
5. Connect your GitHub account
6. Select the `sesame-tts-endpoint` repository
7. Configure the endpoint:
   - **Handler**: `handler.handler`
   - **Python Version**: `3.9`
   - **Memory**: `8GB` (recommended)
   - **GPU**: `NVIDIA A100` (recommended)
8. Click "Deploy"

## 4. Test Your Endpoint

Once deployed, you can test your endpoint using the provided test script:

```bash
python test_handler.py
```

Or use the API directly:

```python
import requests
import base64

# Your RunPod endpoint URL
endpoint_url = "YOUR_RUNPOD_ENDPOINT_URL"

# Load reference audio
with open("reference_audio.wav", "rb") as f:
    reference_audio_b64 = base64.b64encode(f.read()).decode('utf-8')

# Make request
payload = {
    "input": {
        "text": "Hello, this is a test of the Sesame TTS system.",
        "reference_audio": reference_audio_b64,
        "reference_text": "This is the reference text for voice cloning."
    }
}

response = requests.post(endpoint_url, json=payload)
result = response.json()

if result.get("success"):
    # Save generated audio
    audio_data = base64.b64decode(result["audio"])
    with open("generated_audio.wav", "wb") as f:
        f.write(audio_data)
    print("Audio generated successfully!")
else:
    print(f"Error: {result.get('error')}")
```

## Repository Structure

```
sesame-tts-endpoint/
├── handler.py              # Main RunPod handler
├── requirements.txt        # Python dependencies
├── README.md              # Documentation
├── runpod_config.json     # RunPod configuration
├── test_handler.py        # Test script
├── .gitignore            # Git ignore file
└── setup_github.md       # This file
```

## Notes

- The handler includes a mock model for testing when Sesame is not available
- Make sure to install the actual Sesame package for production use
- The endpoint expects base64-encoded WAV audio files
- Reference audio should be clear and high-quality for best results
