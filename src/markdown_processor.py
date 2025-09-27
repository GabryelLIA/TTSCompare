"""
Markdown processor for extracting text content from .md files
"""

import re
from pathlib import Path
from typing import str
import markdown


class MarkdownProcessor:
    """Processes markdown files and extracts readable text for TTS conversion."""
    
    def __init__(self):
        """Initialize the markdown processor."""
        self.md = markdown.Markdown(
            extensions=['markdown.extensions.extra'],
            output_format='html'
        )
    
    def extract_text(self, markdown_file: Path) -> str:
        """
        Extract clean text content from a markdown file.
        
        Args:
            markdown_file: Path to the markdown file
            
        Returns:
            Clean text content suitable for TTS
        """
        try:
            # Read the markdown file
            with open(markdown_file, 'r', encoding='utf-8') as f:
                markdown_content = f.read()
            
            # Convert markdown to HTML
            html_content = self.md.convert(markdown_content)
            
            # Remove HTML tags to get clean text
            clean_text = self._remove_html_tags(html_content)
            
            # Clean up the text for better TTS readability
            clean_text = self._clean_text_for_tts(clean_text)
            
            # Reset the markdown processor for next use
            self.md.reset()
            
            return clean_text
            
        except Exception as e:
            raise Exception(f"Failed to process markdown file: {e}")
    
    def _remove_html_tags(self, html_text: str) -> str:
        """Remove HTML tags from text."""
        # Remove HTML tags
        clean = re.sub(r'<[^>]+>', '', html_text)
        # Decode HTML entities
        clean = clean.replace('&amp;', '&')
        clean = clean.replace('&lt;', '<')
        clean = clean.replace('&gt;', '>')
        clean = clean.replace('&quot;', '"')
        clean = clean.replace('&#39;', "'")
        clean = clean.replace('&nbsp;', ' ')
        return clean
    
    def _clean_text_for_tts(self, text: str) -> str:
        """
        Clean text to make it more suitable for TTS.
        
        Args:
            text: Raw text extracted from markdown
            
        Returns:
            Cleaned text optimized for speech synthesis
        """
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Add pauses after sentences
        text = re.sub(r'([.!?])\s*', r'\1 ', text)
        
        # Add pauses after colons (for lists, etc.)
        text = re.sub(r':\s*', r': ', text)
        
        # Handle common markdown artifacts
        text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)  # Bold
        text = re.sub(r'\*([^*]+)\*', r'\1', text)      # Italic
        text = re.sub(r'`([^`]+)`', r'\1', text)        # Code
        
        # Clean up multiple spaces and newlines
        text = re.sub(r'\n+', ' ', text)
        text = re.sub(r'\s{2,}', ' ', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text