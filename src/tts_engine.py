"""
Text-to-Speech engine using pyttsx3 for local TTS conversion
"""

import pyttsx3
import subprocess
import platform
import shutil
import json
import wave
import numpy as np
from pathlib import Path
from typing import Optional

# Optional Piper TTS imports
try:
    import piper
    import onnxruntime as ort
    PIPER_AVAILABLE = True
except ImportError:
    PIPER_AVAILABLE = False

# Optional Dia TTS imports
try:
    import dia
    import torch
    import numpy as np
    DIA_AVAILABLE = True
except ImportError:
    DIA_AVAILABLE = False


class TTSEngine:
    """Local Text-to-Speech engine wrapper using pyttsx3."""
    
    def __init__(self, rate: int = 200, volume: float = 0.9, voice_id: Optional[str] = None, 
                 voice_type: str = 'enhanced', accent: str = 'en-us'):
        """
        Initialize the TTS engine.
        
        Args:
            rate: Speech rate in words per minute (default: 200)
            volume: Volume level from 0.0 to 1.0 (default: 0.9)
            voice_id: Specific voice ID to use (default: None - use system default)
            voice_type: Voice quality type ('basic', 'enhanced', 'festival') (default: 'enhanced')
            accent: Voice accent ('en-us', 'en-gb', 'en-au') (default: 'en-us')
        """
        self.engine = pyttsx3.init()
        self.rate = rate
        self.volume = volume
        self.voice_id = voice_id
        self.voice_type = voice_type
        self.accent = accent
        self.dia_model = None  # Will be loaded on first use for Dia TTS
        
        # Configure the engine
        self._configure_engine()
    
    def _configure_engine(self):
        """Configure the TTS engine with specified settings."""
        # Set speech rate
        self.engine.setProperty('rate', self.rate)
        
        # Set volume
        self.engine.setProperty('volume', self.volume)
        
        # Set voice if specified
        if self.voice_id:
            voices = self.engine.getProperty('voices')
            for voice in voices:
                if voice.id == self.voice_id:
                    self.engine.setProperty('voice', voice.id)
                    break
    
    def get_available_voices(self) -> list:
        """
        Get list of available voices on the system.
        
        Returns:
            List of voice objects with id, name, and languages
        """
        voices = self.engine.getProperty('voices')
        voice_info = []
        
        for voice in voices:
            voice_info.append({
                'id': voice.id,
                'name': voice.name,
                'languages': voice.languages,
                'gender': getattr(voice, 'gender', 'Unknown'),
                'age': getattr(voice, 'age', 'Unknown')
            })
        
        return voice_info
    
    def text_to_audio(self, text: str, output_file: Path):
        """
        Convert text to audio and save to file.
        
        Args:
            text: Text content to convert to speech
            output_file: Path where the audio file should be saved
        """
        if not text.strip():
            raise ValueError("Text content is empty")
        
        try:
            # Ensure output directory exists
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            # On Linux, use espeak directly as pyttsx3's save_to_file is unreliable
            if platform.system() == "Linux" and shutil.which("espeak"):
                self._text_to_audio_espeak(text, output_file)
            else:
                # Use pyttsx3 for other platforms
                self._text_to_audio_pyttsx3(text, output_file)
            
            # Verify file was created
            if not output_file.exists():
                raise Exception("Audio file was not created successfully")
                
        except Exception as e:
            raise Exception(f"Failed to convert text to audio: {e}")
    
    def _text_to_audio_espeak(self, text: str, output_file: Path):
        """
        Use espeak directly for Linux systems with enhanced voice quality.
        """
        # Check for neural TTS options first
        if self.voice_type == 'dia' and DIA_AVAILABLE:
            return self._text_to_audio_dia(text, output_file)
        elif self.voice_type == 'piper' and PIPER_AVAILABLE:
            return self._text_to_audio_piper(text, output_file)
        elif self.voice_type == 'festival' and shutil.which('festival'):
            return self._text_to_audio_festival(text, output_file)
        elif self.voice_type in ['dia', 'piper', 'festival']:
            # Neural/Festival/Dia requested but not available, fall back to enhanced espeak
            pass
        
        # Calculate espeak speed from our rate (pyttsx3 rate to espeak speed)
        # pyttsx3 default is around 200 WPM, espeak default is 160 WPM
        espeak_speed = max(80, min(500, int(self.rate * 0.8)))  # Convert and clamp
        
        # Voice quality parameters based on voice_type
        voice_params = self._get_espeak_voice_params()
        
        # Build espeak command with enhanced parameters
        cmd = [
            "espeak",
            "-v", voice_params['voice'],  # Voice/accent selection
            "-s", str(espeak_speed),      # Speed in words per minute
            "-a", str(int(self.volume * 200)),  # Amplitude (0-200)
            "-p", str(voice_params['pitch']),   # Pitch (0-99)
            "-g", str(voice_params['gap']),     # Gap between words (ms)
            "-k", str(voice_params['capital']), # Capital letter emphasis
            "-w", str(output_file),       # Write to wav file
            text
        ]
        
        # Run espeak command
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            raise Exception(f"espeak failed: {result.stderr}")
    
    def _get_espeak_voice_params(self) -> dict:
        """
        Get optimized espeak parameters based on voice_type and accent.
        """
        # Base parameters for enhanced quality
        params = {
            'voice': self.accent,
            'pitch': 40,      # Slightly lower pitch sounds more natural
            'gap': 8,         # Small gaps between words for clarity
            'capital': 5      # Moderate emphasis on capitals
        }
        
        # Adjust based on voice type
        if self.voice_type == 'basic':
            params.update({
                'pitch': 50,   # Default pitch
                'gap': 0,      # No extra gaps
                'capital': 20  # Default capital handling
            })
        elif self.voice_type == 'enhanced':
            # Use optimized parameters for natural speech
            if self.accent == 'en-us':
                params.update({
                    'pitch': 42,   # Slightly lower than default for more natural sound
                    'gap': 6,      # Small gaps for better pacing
                    'capital': 3   # Less emphasis on capitals
                })
            elif self.accent == 'en-gb':
                params.update({
                    'pitch': 35,   # Slightly lower for British accent
                    'gap': 10      # More pauses for clarity
                })
            elif self.accent == 'en-au':
                params.update({
                    'voice': 'en',  # Use default English for Australian
                    'pitch': 38
                })
        
        return params
    
    def _text_to_audio_festival(self, text: str, output_file: Path):
        """
        Use Festival for higher quality speech synthesis (when available).
        """
        # Escape quotes in text for Festival and clean up
        escaped_text = text.replace('"', '\\"').replace('\n', ' ').replace('\r', ' ')
        
        # Create Festival script for file output using correct API
        festival_script = f'''(begin
  (voice_kal_diphone)
  (set! utt1 (SynthText "{escaped_text}"))
  (utt.save.wave utt1 "{output_file}"))
'''
        
        # Run Festival with script
        process = subprocess.Popen(['festival'], stdin=subprocess.PIPE, 
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=True)
        stdout, stderr = process.communicate(festival_script, timeout=300)
        
        if process.returncode != 0:
            raise Exception(f"Festival failed: {stderr}")
    
    def _text_to_audio_piper(self, text: str, output_file: Path):
        """
        Use Piper neural TTS for highest quality speech synthesis.
        """
        try:
            # Path to Piper model files
            piper_models_dir = Path('./piper_models')
            model_path = piper_models_dir / 'en_US-amy-medium.onnx'
            config_path = piper_models_dir / 'en_US-amy-medium.onnx.json'
            
            # Check if model files exist
            if not model_path.exists() or not config_path.exists():
                raise Exception(f"Piper model files not found. Please run the model download script.")
            
            # Load config
            with open(config_path, 'r') as f:
                config_dict = json.load(f)
            
            config = piper.PiperConfig.from_dict(config_dict)
            
            # Create ONNX session
            session = ort.InferenceSession(str(model_path))
            
            # Create Piper voice
            voice = piper.PiperVoice(session, config)
            
            # Synthesize speech
            audio_chunks = []
            sample_rate = None
            
            for chunk in voice.synthesize(text):
                audio_chunks.append(chunk.audio_int16_array)
                if sample_rate is None:
                    sample_rate = chunk.sample_rate
            
            # Combine audio chunks
            audio = np.concatenate(audio_chunks)
            
            # Save to WAV file
            with wave.open(str(output_file), 'wb') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(audio.tobytes())
                
        except Exception as e:
            raise Exception(f"Piper TTS failed: {e}")
    
    def _text_to_audio_dia(self, text: str, output_file: Path):
        """
        Use Dia neural TTS for highest quality speech synthesis.
        """
        try:
            # Load Dia model on first use
            if self.dia_model is None:
                print("Loading Dia TTS model (this may take a moment)...")
                self.dia_model = dia.Dia.from_pretrained(
                    'nari-labs/Dia-1.6B-0626',
                    device=torch.device('cpu'),  # Use CPU to avoid GPU memory issues
                    compute_dtype='float32'      # Use float32 for CPU compatibility
                )
                print("Dia model loaded successfully!")
            
            # Generate audio using Dia
            print("Synthesizing speech with Dia TTS...")
            audio_array = self.dia_model.generate(
                text,
                max_tokens=3072,      # Maximum length for generation
                cfg_scale=3.0,        # Classifier-free guidance scale
                temperature=1.2,      # Sampling temperature
                top_p=0.95,          # Nucleus sampling
                verbose=True         # Show generation progress
            )
            
            # Save the generated audio
            self.dia_model.save_audio(str(output_file), audio_array)
            print(f"Audio saved to {output_file}")
                
        except Exception as e:
            raise Exception(f"Dia TTS failed: {e}")
    
    def _text_to_audio_pyttsx3(self, text: str, output_file: Path):
        """
        Use pyttsx3 for non-Linux systems.
        """
        # Save to file
        self.engine.save_to_file(text, str(output_file))
        
        # Process the speech conversion
        self.engine.runAndWait()
    
    def speak_text(self, text: str):
        """
        Speak text immediately (for testing/preview).
        
        Args:
            text: Text content to speak
        """
        if not text.strip():
            raise ValueError("Text content is empty")
        
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            raise Exception(f"Failed to speak text: {e}")
    
    def set_rate(self, rate: int):
        """Set speech rate."""
        self.rate = rate
        self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set volume level (0.0 to 1.0)."""
        if not 0.0 <= volume <= 1.0:
            raise ValueError("Volume must be between 0.0 and 1.0")
        
        self.volume = volume
        self.engine.setProperty('volume', volume)
    
    def set_voice(self, voice_id: str):
        """Set voice by ID."""
        voices = self.engine.getProperty('voices')
        voice_found = False
        
        for voice in voices:
            if voice.id == voice_id:
                self.engine.setProperty('voice', voice.id)
                self.voice_id = voice_id
                voice_found = True
                break
        
        if not voice_found:
            raise ValueError(f"Voice ID '{voice_id}' not found")
    
    def cleanup(self):
        """Clean up the TTS engine resources."""
        try:
            self.engine.stop()
        except:
            pass  # Ignore cleanup errors