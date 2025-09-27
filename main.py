#!/usr/bin/env python3
"""
TTSToPaste - A local TTS application for converting markdown files to audio
"""

import click
import subprocess
import shutil
from pathlib import Path
from src.markdown_processor import MarkdownProcessor
from src.tts_engine import TTSEngine


def prompt_voice_settings():
    """Prompt user for voice engine selection with fixed accent and speed."""
    click.echo("\n🎤 Voice Engine Selection")
    click.echo("═" * 30)
    
    # Voice type selection
    click.echo("\nAvailable voice engines:")
    click.echo("1. Basic     - Fast processing, standard quality")
    click.echo("2. Enhanced  - Optimized naturalness (recommended)")
    
    # Check for neural TTS options
    festival_available = shutil.which('festival') is not None
    piper_available = False
    dia_available = False
    
    try:
        import piper
        piper_models_dir = Path('./piper_models')
        piper_available = (piper_models_dir / 'en_US-amy-medium.onnx').exists()
    except ImportError:
        pass
    
    try:
        import dia
        dia_available = True
    except ImportError:
        pass
    
    option_num = 3
    
    if festival_available:
        click.echo(f"{option_num}. Festival  - Traditional high quality")
        max_choice = option_num
        option_num += 1
    
    if piper_available:
        click.echo(f"{option_num}. Piper     - Neural TTS, high quality synthesis")
        max_choice = option_num
        option_num += 1
        
    if dia_available:
        click.echo(f"{option_num}. Dia       - Advanced neural TTS, state-of-the-art quality")
        max_choice = option_num
        option_num += 1
    
    # Show unavailable options
    if not festival_available:
        click.echo(f"{option_num}. Festival  - (Not available - install: sudo apt-get install festival)")
        option_num += 1
    if not piper_available:
        click.echo(f"{option_num}. Piper     - (Not available - Piper models not downloaded)")
        option_num += 1
    if not dia_available:
        click.echo(f"{option_num}. Dia       - (Not available - install: pip install git+https://github.com/nari-labs/dia.git)")
        option_num += 1
        
    if max_choice == 2:  # Only basic and enhanced are available
        max_choice = 2
    
    while True:
        try:
            default_choice = 3 if festival_available else (4 if piper_available else (5 if dia_available else 2))
            choice = click.prompt("\nSelect voice engine", type=int, default=default_choice)
            if 1 <= choice <= max_choice:
                break
            click.echo(f"Please enter a number between 1 and {max_choice}")
        except click.Abort:
            raise click.ClickException("Aborted by user")
    
    # Map choice to voice type based on availability and new order: Basic, Enhanced, Festival, Piper, Dia
    if choice == 1:
        voice_type = 'basic'
    elif choice == 2:
        voice_type = 'enhanced'
    elif choice == 3:
        if festival_available:
            voice_type = 'festival'
        elif piper_available:
            voice_type = 'piper'
        elif dia_available:
            voice_type = 'dia'
        else:
            voice_type = 'enhanced'  # Fallback
    elif choice == 4:
        if festival_available and piper_available:
            voice_type = 'piper'
        elif festival_available and dia_available:
            voice_type = 'dia'
        elif piper_available and dia_available:
            voice_type = 'dia'
        else:
            voice_type = 'enhanced'  # Fallback
    elif choice == 5:
        if festival_available and piper_available and dia_available:
            voice_type = 'dia'
        elif piper_available and dia_available:
            voice_type = 'dia'
        else:
            voice_type = 'enhanced'  # Fallback
    else:
        voice_type = 'enhanced'  # Default fallback
    
    # Fixed settings for optimal quality
    accent = 'en-us'  # American English
    voice_rate = 250  # Fast, clear speech
    
    click.echo(f"\n⚙️  Using: {accent.upper()} accent, {voice_rate} WPM")
    
    return voice_type, accent, voice_rate


def play_audio_file(audio_file: Path):
    """Play audio file using system audio player."""
    if not audio_file.exists():
        click.echo(f"Audio file not found: {audio_file}")
        return False
    
    # Try different audio players available on Linux
    players = ['paplay', 'aplay', 'play', 'ffplay', 'mplayer', 'vlc']
    
    for player in players:
        if shutil.which(player):
            try:
                if player == 'paplay':
                    # PulseAudio player (most common on Ubuntu)
                    subprocess.run([player, str(audio_file)], check=True, 
                                 capture_output=True)
                elif player == 'aplay':
                    # ALSA player
                    subprocess.run([player, str(audio_file)], check=True,
                                 capture_output=True)
                elif player == 'play':
                    # SoX player
                    subprocess.run([player, str(audio_file)], check=True,
                                 capture_output=True)
                elif player == 'ffplay':
                    # FFmpeg player (quiet mode)
                    subprocess.run([player, '-nodisp', '-autoexit', str(audio_file)], 
                                 check=True, capture_output=True)
                elif player in ['mplayer', 'vlc']:
                    # Media players
                    subprocess.run([player, str(audio_file)], check=True,
                                 capture_output=True)
                
                click.echo(f"🔊 Playing audio with {player}...")
                return True
            except subprocess.CalledProcessError:
                continue
            except FileNotFoundError:
                continue
    
    click.echo("⚠️  No suitable audio player found. Install one of: paplay, aplay, play, ffplay")
    click.echo(f"   Audio file saved at: {audio_file}")
    return False


@click.command()
@click.argument('markdown_file', type=click.Path(exists=True, path_type=Path))
@click.option('--output', '-o', type=click.Path(path_type=Path), 
              help='Output audio file path (default: output/audio.wav)')
@click.option('--voice-rate', '-r', default=200, type=int,
              help='Speech rate (words per minute, default: 200)')
@click.option('--voice-type', '-t', default='enhanced', 
              type=click.Choice(['basic', 'enhanced', 'festival', 'piper', 'dia'], case_sensitive=False),
              help='Voice quality type (default: enhanced)')
@click.option('--accent', '-a', default='en-us',
              type=click.Choice(['en-us', 'en-gb', 'en-au'], case_sensitive=False),
              help='Voice accent (default: en-us)')
@click.option('--interactive', '-i', is_flag=True,
              help='Interactive mode: prompt for voice settings and play audio')
@click.option('--play', '-p', is_flag=True,
              help='Play audio file after conversion')
def main(markdown_file: Path, output: Path, voice_rate: int, voice_type: str, accent: str, interactive: bool, play: bool):
    """Convert markdown file to audio using local TTS."""
    
    # Handle interactive mode
    if interactive or (not any([voice_type != 'enhanced', accent != 'en-us', voice_rate != 200])):
        # If user just ran "python main.py file.md" without options, enable interactive mode
        if not interactive and voice_type == 'enhanced' and accent == 'en-us' and voice_rate == 200:
            click.echo("💡 No voice options specified. Entering interactive mode...")
            interactive = True
        
        if interactive:
            voice_type, accent, voice_rate = prompt_voice_settings()
            play = True  # Auto-enable playback in interactive mode
    
    # Set default output if not provided
    if not output:
        output = Path('output') / f"{markdown_file.stem}.wav"
    
    # Ensure output directory exists
    output.parent.mkdir(parents=True, exist_ok=True)
    
    click.echo(f"\n📄 Processing markdown file: {markdown_file}")
    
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
        click.echo(f"\n🎤 Converting text to speech using {voice_type} voice with {accent} accent...")
        tts_engine.text_to_audio(text_content, output)
        
        click.echo(f"✅ Audio file saved: {output}")
        
        # Play audio if requested or in interactive mode
        if play:
            click.echo("\n🎵 Playing audio...")
            success = play_audio_file(output)
            if success:
                click.echo("✨ Playback completed!")
        
        click.echo("\n🎉 Done!")
        
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        return 1


if __name__ == "__main__":
    main()