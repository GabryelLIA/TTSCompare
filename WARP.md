# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

TTSToPaste is a local text-to-speech application that converts Markdown files to audio without relying on third-party APIs. It uses `pyttsx3` for offline TTS conversion, processes Markdown files for clean text extraction, and provides a CLI interface built with Click.

## Common Commands

### Setup and Installation
```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install system dependencies (Linux only)
sudo apt-get install espeak espeak-data libespeak1 libespeak-dev
```

### Basic Usage
```bash
# Interactive mode - prompts for voice settings and plays audio
python main.py sample.md

# Convert with specific settings
python main.py README.md --voice-type festival --accent en-gb --voice-rate 180

# Convert and play audio
python main.py sample.md --voice-type festival --play

# Explicit interactive mode
python main.py sample.md --interactive

# Show help
python main.py --help
```

### Interactive Mode
```bash
# Run without options to enter interactive mode
python main.py sample.md
# This will prompt for:
# - Voice engine selection (Basic/Enhanced/Neural/Festival)
# - Automatic audio playback after conversion
# - Fixed settings: EN-US accent, 250 WPM for optimal quality
```

### Development Commands
```bash
# Test the application with sample file
python main.py sample.md --voice-rate 150

# Check available voices programmatically
python -c "from src.tts_engine import TTSEngine; engine = TTSEngine(); voices = engine.get_available_voices(); [print(f'ID: {v[\"id\"]}, Name: {v[\"name\"]}') for v in voices]"

# Run module directly for testing
python -m src.tts_engine
python -m src.markdown_processor
```

### System Validation
```bash
# Verify pyttsx3 installation and TTS functionality
python -c "import pyttsx3; engine = pyttsx3.init(); print('TTS engine initialized successfully')"

# Test markdown processing
python -c "from src.markdown_processor import MarkdownProcessor; mp = MarkdownProcessor(); print('Markdown processor ready')"
```

## Architecture Overview

### Core Components

**MarkdownProcessor (`src/markdown_processor.py`)**
- Converts Markdown files to clean, TTS-ready text
- Uses the `markdown` library with 'extra' extensions for enhanced parsing
- Implements HTML tag removal and text cleaning optimized for speech synthesis
- Handles common Markdown formatting (bold, italic, code blocks) for better audio output

**TTSEngine (`src/tts_engine.py`)**
- Wrapper around `pyttsx3` for local text-to-speech conversion
- Provides configurable speech rate, volume, and voice selection
- Supports both file output and immediate speech for testing
- Includes voice management and system voice discovery functionality

**CLI Interface (`main.py`)**
- Built with Click framework for robust command-line interaction
- Handles argument parsing, file validation, and error management
- Orchestrates the markdown processing and TTS conversion pipeline
- Provides user feedback and progress indication

### Data Flow
1. CLI receives markdown file path and configuration options
2. MarkdownProcessor extracts and cleans text from the markdown file
3. TTSEngine converts the processed text to audio using local TTS capabilities
4. Audio file is saved to the specified output location (default: `output/` directory)

## Development Guidelines

### Code Organization
- Main business logic is separated into focused modules (`src/` directory)
- CLI interface is isolated in `main.py` for clear separation of concerns
- Each class has a single responsibility (markdown processing vs TTS conversion)

### File Handling Patterns
- Use `pathlib.Path` objects for all file operations
- Implement proper error handling for file I/O operations
- Create output directories automatically using `mkdir(parents=True, exist_ok=True)`

### TTS Configuration
- Speech rate default: 200 WPM (configurable via `--voice-rate`)
- Volume default: 0.9 (90%)
- Audio format: WAV (pyttsx3 limitation)
- Voice quality: 4 levels available (basic, enhanced, neural, festival)
- Voice accents: US English (en-us), British English (en-gb), Australian English (en-au)

### Voice Quality Options

**Basic Voice (`--voice-type basic`)**
- Fastest processing
- Standard espeak quality
- Suitable for quick testing and drafts

**Enhanced Voice (`--voice-type enhanced`)** - Default
- Improved naturalness with optimized pitch and pacing
- Small gaps between words for better clarity
- Reduced robotic sound through lower pitch settings
- Best balance of quality and speed

**Neural Voice (`--voice-type piper`)** - Highest Quality
- Neural TTS using Piper engine for exceptional naturalness
- Human-like speech quality with proper intonation and emotion
- CPU-efficient neural synthesis (60MB model)
- Requires Piper models to be downloaded
- Best option for high-quality, natural-sounding speech

**Festival Voice (`--voice-type festival`)**
- High-quality traditional synthesis
- More natural than espeak but less than neural
- Moderate processing time
- Requires: `sudo apt-get install festival festvox-kallpc16k`

### Error Handling
- All modules implement comprehensive exception handling
- CLI provides user-friendly error messages
- File existence and permissions are validated before processing

## Platform-Specific Notes

### Linux (Ubuntu/Debian)
- Requires `espeak` package installation for TTS functionality
- Uses espeak engine through pyttsx3

### macOS
- Uses built-in speech synthesis (no additional dependencies)
- Better voice quality and selection options available

### Windows
- Uses SAPI5 speech synthesis (built-in)
- No additional system packages required

## Testing and Validation

### Manual Testing
```bash
# Test with sample file (default enhanced quality)
python main.py sample.md

# Test different voice qualities
python main.py sample.md --voice-type basic    # Fast, standard quality
python main.py sample.md --voice-type enhanced # Natural sound (default)
python main.py sample.md --voice-type piper    # Neural TTS, highest quality
python main.py sample.md --voice-type festival # Traditional high quality

# Test different accents
python main.py sample.md --accent en-us  # American English
python main.py sample.md --accent en-gb  # British English
python main.py sample.md --accent en-au  # Australian English

# Test different speech rates
python main.py sample.md --voice-rate 100  # Slow
python main.py sample.md --voice-rate 300  # Fast

# Test output path handling
python main.py README.md --output test_audio.wav

# Combine quality options
python main.py sample.md --voice-type enhanced --accent en-gb --voice-rate 180
```

### Debugging Audio Issues
- Verify system TTS is working: test with system speech tools
- Check file permissions in output directory
- Validate markdown file encoding (should be UTF-8)
- Test with minimal text content first
- On Linux: If you get "Audio file was not created successfully", ensure espeak is installed and working

### Linux-Specific Notes
The application automatically detects Linux systems and uses `espeak` directly instead of pyttsx3's `save_to_file` method, which is unreliable on Linux. This provides better audio file generation while maintaining the same API.

### Common Import Errors
- If you get `ImportError: cannot import name 'str' from 'typing'`, this indicates an incorrect import in the code that needs to be fixed by removing `from typing import str` (str is a built-in type)

## Future Development Areas

The codebase is designed to support planned enhancements:
- Multiple audio format support (beyond WAV)
- Batch processing capabilities
- Configuration file support
- Progress indicators for long texts
- Audio playback preview functionality

When implementing new features, maintain the modular architecture and ensure compatibility with the existing CLI interface.