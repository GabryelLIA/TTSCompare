# TTSToPaste

A local text-to-speech (TTS) application that converts Markdown files to audio without relying on third-party APIs like ElevenLabs or Google TTS.

## Features

- **Local TTS**: Uses `pyttsx3` for offline text-to-speech conversion
- **Markdown Processing**: Converts `.md` files to clean, readable text
- **Audio Output**: Saves speech as audio files (WAV format)
- **Customizable**: Adjustable speech rate and voice settings
- **CLI Interface**: Simple command-line interface for easy usage

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd TTSToPaste
```

2. Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Convert a markdown file to audio:
```bash
python main.py example.md
```

This will create an audio file at `output/example.wav`.

### Advanced Usage

Specify custom output file and speech rate:
```bash
python main.py example.md --output custom_audio.wav --voice-rate 150
```

### Command Line Options

- `markdown_file`: Path to the input markdown file (required)
- `--output` / `-o`: Output audio file path (default: `output/<filename>.wav`)
- `--voice-rate` / `-r`: Speech rate in words per minute (default: 200)

### Example

```bash
# Convert README.md to audio at 180 WPM
python main.py README.md --voice-rate 180 --output docs/readme_audio.wav
```

## Project Structure

```
TTSToPaste/
├── main.py                 # Main CLI application
├── src/
│   ├── __init__.py
│   ├── markdown_processor.py  # Markdown text extraction
│   └── tts_engine.py          # TTS functionality
├── output/                 # Generated audio files
├── tests/                  # Test files (future)
├── docs/                   # Additional documentation
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Dependencies

- **pyttsx3**: Local text-to-speech engine
- **markdown**: Markdown to HTML conversion
- **click**: Command-line interface framework

## System Requirements

### Linux (Ubuntu/Debian)
```bash
sudo apt-get install espeak espeak-data libespeak1 libespeak-dev
```

### macOS
Built-in speech synthesis is used (no additional packages needed).

### Windows
Built-in SAPI5 speech synthesis is used (no additional packages needed).

## Development

### Running Tests
```bash
# Future: pytest tests/
```

### Code Structure

- `MarkdownProcessor`: Handles markdown file parsing and text extraction
- `TTSEngine`: Wrapper around pyttsx3 for speech synthesis
- `main.py`: CLI interface using Click framework

## Troubleshooting

### Common Issues

1. **No audio output**: Ensure your system has TTS capabilities installed
2. **Voice not found**: Use default system voice or check available voices
3. **File not found**: Check markdown file path and permissions

### Getting Available Voices

To see available voices on your system, you can modify the TTS engine to list them:

```python
from src.tts_engine import TTSEngine
engine = TTSEngine()
voices = engine.get_available_voices()
for voice in voices:
    print(f"ID: {voice['id']}, Name: {voice['name']}")
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests (when test framework is available)
5. Submit a pull request

## License

This project is open source. Feel free to use and modify as needed.

## Future Enhancements

- [ ] Support for multiple audio formats (MP3, OGG)
- [ ] Voice selection via CLI
- [ ] Batch processing of multiple files
- [ ] Configuration file support
- [ ] Progress indicators for long texts
- [ ] Audio playback preview
- [ ] Better text preprocessing for technical content