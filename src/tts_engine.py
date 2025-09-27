"""
Text-to-Speech engine using pyttsx3 for local TTS conversion
"""

import pyttsx3
from pathlib import Path
from typing import Optional


class TTSEngine:
    """Local Text-to-Speech engine wrapper using pyttsx3."""
    
    def __init__(self, rate: int = 200, volume: float = 0.9, voice_id: Optional[str] = None):
        """
        Initialize the TTS engine.
        
        Args:
            rate: Speech rate in words per minute (default: 200)
            volume: Volume level from 0.0 to 1.0 (default: 0.9)
            voice_id: Specific voice ID to use (default: None - use system default)
        """
        self.engine = pyttsx3.init()
        self.rate = rate
        self.volume = volume
        self.voice_id = voice_id
        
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
            
            # Save to file
            self.engine.save_to_file(text, str(output_file))
            
            # Process the speech conversion
            self.engine.runAndWait()
            
            # Verify file was created
            if not output_file.exists():
                raise Exception("Audio file was not created successfully")
                
        except Exception as e:
            raise Exception(f"Failed to convert text to audio: {e}")
    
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