#!/usr/bin/env python3
"""
TTSToPaste - A local TTS application for converting markdown files to audio
"""

import click
from pathlib import Path
from src.markdown_processor import MarkdownProcessor
from src.tts_engine import TTSEngine


@click.command()
@click.argument('markdown_file', type=click.Path(exists=True, path_type=Path))
@click.option('--output', '-o', type=click.Path(path_type=Path), 
              help='Output audio file path (default: output/audio.wav)')
@click.option('--voice-rate', '-r', default=200, type=int,
              help='Speech rate (words per minute, default: 200)')
@click.option('--voice-type', '-t', default='enhanced', 
              type=click.Choice(['basic', 'enhanced', 'festival'], case_sensitive=False),
              help='Voice quality type (default: enhanced)')
@click.option('--accent', '-a', default='en-us',
              type=click.Choice(['en-us', 'en-gb', 'en-au'], case_sensitive=False),
              help='Voice accent (default: en-us)')
def main(markdown_file: Path, output: Path, voice_rate: int, voice_type: str, accent: str):
    """Convert markdown file to audio using local TTS."""
    
    # Set default output if not provided
    if not output:
        output = Path('output') / f"{markdown_file.stem}.wav"
    
    # Ensure output directory exists
    output.parent.mkdir(parents=True, exist_ok=True)
    
    click.echo(f"Processing markdown file: {markdown_file}")
    
    try:
        # Process markdown file
        processor = MarkdownProcessor()
        text_content = processor.extract_text(markdown_file)
        
        if not text_content.strip():
            click.echo("Warning: No text content found in markdown file")
            return
        
        click.echo(f"Extracted {len(text_content)} characters of text")
        
        # Convert to speech
        tts_engine = TTSEngine(rate=voice_rate, voice_type=voice_type.lower(), accent=accent.lower())
        click.echo(f"Converting text to speech using {voice_type} voice with {accent} accent...")
        tts_engine.text_to_audio(text_content, output)
        
        click.echo(f"Audio file saved: {output}")
        click.echo("Done!")
        
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        return 1


if __name__ == "__main__":
    main()