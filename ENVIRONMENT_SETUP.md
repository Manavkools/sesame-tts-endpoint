# Environment Setup for RunPod

## Required Environment Variables

Set the following environment variable in your RunPod deployment:

### HF_TOKEN
- **Variable Name**: `HF_TOKEN`
- **Value**: Your Hugging Face token (e.g., `hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`)
- **Description**: Required to access the Sesame CSM 1B model from Hugging Face

## How to Set Environment Variables in RunPod

1. **Go to your RunPod endpoint settings**
2. **Navigate to "Environment Variables" or "Secrets" tab**
3. **Add the following:**
   - **Name**: `HF_TOKEN`
   - **Value**: Your actual Hugging Face token
4. **Save the configuration**

## Getting Your Hugging Face Token

1. Go to [Hugging Face Settings](https://huggingface.co/settings/tokens)
2. Click "New token"
3. Give it a name (e.g., "RunPod TTS")
4. Select "Read" permissions
5. Copy the token and use it as `HF_TOKEN` in RunPod

## Model Access

The Sesame CSM 1B model requires authentication to access. Make sure your token has the necessary permissions to download the model.

## Testing

Once deployed with the environment variable set, the handler will automatically use your token to load the model from Hugging Face.
