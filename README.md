# Sesame CSM 1B Text-to-Speech API

A RunPod serverless endpoint for text-to-speech generation using the Sesame CSM 1B model with reference audio cloning.

## Features

- **Voice Cloning**: Generate speech that matches the style and characteristics of reference audio
- **High Quality**: Uses the Sesame CSM 1B model for state-of-the-art TTS
- **Serverless**: Deploy on RunPod for scalable, cost-effective inference
- **Easy Integration**: Simple REST API interface

## Setup

### Prerequisites

- RunPod account
- GitHub account
- Basic knowledge of text-to-speech APIs

### Installation

1. **Clone this repository**:
   ```bash
   git clone <your-repo-url>
   cd sesame-tts-endpoint
   ```

2. **Deploy to RunPod**:
   - Go to [RunPod Serverless](https://runpod.io/serverless)
   - Create a new serverless endpoint
   - Connect your GitHub repository
   - Select this repository
   - RunPod will automatically build and deploy

### Configuration

The endpoint expects the following input format:

```json
{
  "input": {
    "text": "The text you want to convert to speech",
    "reference_audio": "base64_encoded_audio_file",
    "reference_text": "Optional: text corresponding to reference audio"
  }
}
```

### Response Format

```json
{
  "audio": "base64_encoded_generated_audio",
  "text": "The input text",
  "success": true
}
```

## Usage Examples

### Python Example

```python
import requests
import base64

# Load your reference audio file
with open("reference_audio.wav", "rb") as f:
    reference_audio_b64 = base64.b64encode(f.read()).decode('utf-8')

# Prepare the request
payload = {
    "input": {
        "text": "Hello, this is a test of the Sesame TTS system.",
        "reference_audio": reference_audio_b64,
        "reference_text": "This is the reference text for voice cloning."
    }
}

# Make the request
response = requests.post("YOUR_RUNPOD_ENDPOINT_URL", json=payload)
result = response.json()

# Save the generated audio
if result.get("success"):
    audio_data = base64.b64decode(result["audio"])
    with open("generated_audio.wav", "wb") as f:
        f.write(audio_data)
    print("Audio generated successfully!")
else:
    print(f"Error: {result.get('error')}")
```

### cURL Example

```bash
curl -X POST "YOUR_RUNPOD_ENDPOINT_URL" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "text": "Hello world",
      "reference_audio": "base64_encoded_audio_here"
    }
  }'
```

## Model Information

This endpoint uses the **Sesame CSM 1B** model, which is a state-of-the-art text-to-speech model capable of:

- High-quality voice synthesis
- Voice cloning from reference audio
- Natural prosody and intonation
- Support for multiple languages

## API Endpoints

- **POST** `/` - Main TTS generation endpoint

## Error Handling

The API returns appropriate error messages for common issues:

- Missing text input
- Invalid reference audio
- Model loading failures
- Audio processing errors

## Performance

- **Cold Start**: ~10-15 seconds (model loading)
- **Warm Inference**: ~2-5 seconds per request
- **Memory Usage**: ~4-8GB RAM
- **GPU**: Recommended for optimal performance

## Troubleshooting

### Common Issues

1. **Model Loading Errors**: Ensure sufficient memory allocation
2. **Audio Format Issues**: Use WAV format for reference audio
3. **Timeout Errors**: Increase timeout settings in RunPod configuration

### Support

For issues and questions:
- Check the RunPod logs for detailed error messages
- Ensure your reference audio is in the correct format
- Verify the model is properly loaded

## License

This project is open source. Please check the Sesame model license for commercial usage.

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.
