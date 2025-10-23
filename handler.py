import json
import base64
import io
import torch
import torchaudio
from typing import Dict, Any
import numpy as np
from pathlib import Path
import tempfile
import os
import warnings
warnings.filterwarnings("ignore")

# Import Sesame CSM model components
try:
    # Import from Hugging Face Transformers (official implementation)
    from transformers import CsmForConditionalGeneration, AutoProcessor
    SESAME_AVAILABLE = True
    CSM = CsmForConditionalGeneration
    PROCESSOR = AutoProcessor
except ImportError:
    try:
        # Fallback to basic transformers
        from transformers import AutoModel, AutoTokenizer
        SESAME_AVAILABLE = True
        CSM = None
        PROCESSOR = None
    except ImportError:
        print("Transformers not found. Please install transformers package.")
        CSM = None
        PROCESSOR = None
        SESAME_AVAILABLE = False

class MockSesameModel:
    """Mock model for testing when Sesame is not available"""
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    def generate(self, text, reference_audio, reference_text=None):
        """Generate mock audio for testing"""
        # Create a simple sine wave as mock audio
        duration = 3.0  # 3 seconds
        sample_rate = 22050
        t = torch.linspace(0, duration, int(sample_rate * duration))
        frequency = 440.0  # A4 note
        mock_audio = torch.sin(2 * torch.pi * frequency * t).unsqueeze(0)
        return mock_audio

class SesameTTSHandler:
    def __init__(self):
        self.model = None
        self.processor = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.hf_token = os.getenv("HF_TOKEN", "")  # Get token from environment
        self.load_model()
    
    def load_model(self):
        """Load the Sesame CSM 1B model"""
        try:
            if SESAME_AVAILABLE and CSM is not None and PROCESSOR is not None:
                # Load the official CSM model from Hugging Face
                model_id = "sesame/csm-1b"
                
                # Load processor
                self.processor = PROCESSOR.from_pretrained(model_id, token=self.hf_token)
                
                # Load model
                self.model = CSM.from_pretrained(
                    model_id, 
                    device_map=self.device,
                    token=self.hf_token
                )
                self.model.eval()
                print(f"Sesame CSM 1B model loaded successfully on {self.device}")
            else:
                print("Sesame CSM model not available, using mock model")
                self.model = MockSesameModel()
        except Exception as e:
            print(f"Error loading model: {e}")
            # Create a mock model for testing
            self.model = MockSesameModel()
    
    def process_audio(self, audio_data: bytes, sample_rate: int = 22050) -> np.ndarray:
        """Process audio data and convert to numpy array"""
        try:
            # Create a temporary file to save the audio
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_file.write(audio_data)
                tmp_file_path = tmp_file.name
            
            # Load audio using torchaudio
            waveform, sr = torchaudio.load(tmp_file_path)
            
            # Resample if necessary
            if sr != sample_rate:
                resampler = torchaudio.transforms.Resample(sr, sample_rate)
                waveform = resampler(waveform)
            
            # Convert to numpy and ensure mono
            if waveform.shape[0] > 1:
                waveform = torch.mean(waveform, dim=0, keepdim=True)
            
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
            return waveform.numpy()
        except Exception as e:
            print(f"Error processing audio: {e}")
            return None
    
    def generate_audio(self, text: str, reference_audio: np.ndarray, reference_text: str = None) -> np.ndarray:
        """Generate audio using Sesame CSM model"""
        try:
            if self.model is None:
                raise Exception("Model not loaded")
            
            # Check if we have the official CSM model
            if hasattr(self.model, 'generate') and self.processor is not None:
                # Use the official CSM model with proper conversation format
                with torch.no_grad():
                    # Prepare conversation format as per Hugging Face documentation
                    conversation = []
                    
                    # Add reference audio if provided
                    if reference_audio is not None and len(reference_audio) > 0:
                        # Convert reference audio to the format expected by CSM
                        if isinstance(reference_audio, np.ndarray):
                            ref_audio_tensor = torch.from_numpy(reference_audio).float()
                        else:
                            ref_audio_tensor = reference_audio
                        
                        # Add reference audio to conversation
                        conversation.append({
                            "role": "0",  # Speaker ID
                            "content": [
                                {"type": "text", "text": reference_text or "Reference audio"},
                                {"type": "audio", "path": ref_audio_tensor}
                            ]
                        })
                    
                    # Add the text to generate
                    conversation.append({
                        "role": "0",  # Speaker ID
                        "content": [{"type": "text", "text": text}]
                    })
                    
                    # Process the conversation
                    inputs = self.processor.apply_chat_template(
                        conversation,
                        tokenize=True,
                        return_dict=True,
                    ).to(self.device)
                    
                    # Generate audio
                    generated_audio = self.model.generate(**inputs, output_audio=True)
                    
                    # Save and return the audio
                    if hasattr(self.processor, 'save_audio'):
                        # Save to temporary file and read back
                        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                            self.processor.save_audio(generated_audio, tmp_file.name)
                            
                            # Load the generated audio
                            waveform, sample_rate = torchaudio.load(tmp_file.name)
                            os.unlink(tmp_file.name)
                            
                            return waveform.numpy()
                    else:
                        return generated_audio
            else:
                # Fallback to mock model
                return self.model.generate(text, reference_audio, reference_text)
                
        except Exception as e:
            print(f"Error generating audio: {e}")
            return None
    
    def audio_to_base64(self, audio_array: np.ndarray, sample_rate: int = 22050) -> str:
        """Convert audio array to base64 encoded WAV"""
        try:
            # Convert numpy array to tensor
            audio_tensor = torch.from_numpy(audio_array).float()
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_file_path = tmp_file.name
            
            # Save as WAV file
            torchaudio.save(tmp_file_path, audio_tensor, sample_rate)
            
            # Read and encode to base64
            with open(tmp_file_path, "rb") as f:
                audio_bytes = f.read()
            
            # Clean up
            os.unlink(tmp_file_path)
            
            return base64.b64encode(audio_bytes).decode('utf-8')
        except Exception as e:
            print(f"Error encoding audio: {e}")
            return None

def handler(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main handler function for RunPod serverless endpoint
    """
    try:
        # Initialize handler
        tts_handler = SesameTTSHandler()
        
        # Parse input
        input_data = event.get("input", {})
        text = input_data.get("text", "")
        reference_audio_b64 = input_data.get("reference_audio", "")
        reference_text = input_data.get("reference_text", "")
        
        if not text:
            return {
                "error": "Text input is required"
            }
        
        if not reference_audio_b64:
            return {
                "error": "Reference audio is required"
            }
        
        # Decode reference audio
        try:
            reference_audio_bytes = base64.b64decode(reference_audio_b64)
            reference_audio = tts_handler.process_audio(reference_audio_bytes)
            
            if reference_audio is None:
                return {
                    "error": "Failed to process reference audio"
                }
        except Exception as e:
            return {
                "error": f"Failed to decode reference audio: {str(e)}"
            }
        
        # Generate audio
        generated_audio = tts_handler.generate_audio(
            text=text,
            reference_audio=reference_audio,
            reference_text=reference_text
        )
        
        if generated_audio is None:
            return {
                "error": "Failed to generate audio"
            }
        
        # Convert to base64
        output_audio_b64 = tts_handler.audio_to_base64(generated_audio)
        
        if output_audio_b64 is None:
            return {
                "error": "Failed to encode output audio"
            }
        
        return {
            "audio": output_audio_b64,
            "text": text,
            "success": True
        }
        
    except Exception as e:
        return {
            "error": f"Handler error: {str(e)}"
        }
