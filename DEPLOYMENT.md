# Deployment Guide for Sesame TTS Endpoint

## Quick Start

1. **Push to GitHub** (follow `setup_github.md`)
2. **Deploy to RunPod** (follow `setup_github.md`)
3. **Test your endpoint** using `example_usage.py`

## Files Overview

- `handler.py` - Main RunPod serverless handler
- `requirements.txt` - Python dependencies
- `Dockerfile` - Container configuration
- `test_handler.py` - Local testing script
- `example_usage.py` - API usage example
- `README.md` - Full documentation
- `setup_github.md` - GitHub setup instructions

## API Usage

### Input Format
```json
{
  "input": {
    "text": "Text to convert to speech",
    "reference_audio": "base64_encoded_wav_file",
    "reference_text": "Optional reference text"
  }
}
```

### Output Format
```json
{
  "audio": "base64_encoded_generated_audio",
  "text": "Input text",
  "success": true
}
```

## Testing

### Local Testing
```bash
python test_handler.py
```

### API Testing
```bash
python example_usage.py
```

## Troubleshooting

1. **Model Loading Issues**: Ensure sufficient memory (8GB+)
2. **Audio Format Issues**: Use WAV format for reference audio
3. **Timeout Issues**: Increase timeout in RunPod settings
4. **Import Errors**: Check that all dependencies are installed

## Production Notes

- The handler includes a mock model for testing
- For production, install the actual Sesame package
- Monitor memory usage and adjust RunPod settings accordingly
- Consider using GPU acceleration for better performance
