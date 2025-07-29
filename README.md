# Bilingual Transcription System v2.1 (Phase 1 Enhanced)

A professional web application for transcribing audio and video files with support for Urdu and English languages, featuring automatic translation, speaker diarization, comprehensive analytics, and advanced export formats with a modern React frontend.

## Features

- 🎵 **Multi-format Support**: Audio (MP3, WAV, M4A) and Video (MP4, AVI, MOV, MKV, FLV, WEBM)
- 🌐 **Bilingual Transcription**: Urdu and English with automatic language detection
- 🔄 **Auto Translation**: Translate between Urdu, English, Hindi, and Arabic
- 🎭 **Speaker Diarization**: Automatic detection and labeling of multiple speakers
- 📊 **Comprehensive Analytics**: Detailed statistics and quality metrics
- 📝 **Advanced Export Formats**: JSON, XML, CSV, WebVTT, EBU-STL, Markdown, and more
- 🎨 **Professional UI**: Modern React frontend with Tailwind CSS
- 📊 **Real-time Progress**: Live progress updates during transcription
- 🎛️ **Advanced Settings**: Noise reduction, audio normalization, model selection
- 📱 **Responsive Design**: Works on desktop and mobile devices

## System Requirements

- Python 3.8 or higher
- Node.js 16 or higher
- FFmpeg (for audio/video processing)
- 4GB+ RAM recommended
- Internet connection for model downloads

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd transcriber
```

### 2. Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Start the Flask backend
python app.py
```

The backend will run on `http://localhost:5000`

### 3. Frontend Setup

```bash
# Navigate to the frontend directory
cd transcribing-system

# Install Node.js dependencies
npm install

# Start the development server
npm run dev
```

The frontend will run on `http://localhost:5173`

### 4. Usage

1. Open your browser and go to `http://localhost:5173`
2. Wait for the transcription system to initialize
3. Upload an audio or video file
4. Configure transcription settings
5. Click "Start Transcription"
6. View and download results

## Project Structure

```
transcriber/
├── app.py                          # Flask backend API
├── bilingual_transcriber_gui.py    # Core transcription logic
├── requirements.txt                # Python dependencies
├── uploads/                        # Uploaded files (auto-created)
└── transcribing-system/            # React frontend
    ├── src/
    │   ├── components/             # React components
    │   │   ├── FileUpload.jsx
    │   │   ├── ProgressIndicator.jsx
    │   │   ├── SettingsPanel.jsx
    │   │   └── TranscriptionResults.jsx
    │   ├── services/               # API services
    │   │   └── api.js
    │   ├── App.jsx                 # Main application
    │   └── index.css               # Styles
    ├── package.json                # Node.js dependencies
    └── tailwind.config.js          # Tailwind configuration
```

## API Endpoints

- `GET /api/health` - Health check
- `POST /api/initialize` - Initialize transcription system
- `POST /api/upload` - Upload media file
- `POST /api/transcribe` - Start transcription (with speaker diarization support)
- `GET /api/progress` - Get progress updates
- `POST /api/translate` - Translate text
- `POST /api/download/<format>` - Download results (supports 10+ formats)
- `POST /api/cleanup` - Clean up files

### Supported Export Formats

- `txt` - Plain text
- `srt` - SRT subtitles
- `json` - Structured JSON with metadata and analytics
- `xml` - XML format with timestamps
- `vtt` - WebVTT subtitles
- `csv` - CSV with timestamps and word counts
- `md` - Markdown documentation
- `stl` - EBU-STL broadcast standard
- `speaker_txt` - Text with speaker annotations
- `speaker_srt` - SRT with speaker labels

## Configuration

### Backend Settings

The backend automatically handles:
- Dependency installation
- Model downloading
- Audio processing
- File cleanup

### Frontend Settings

Configure transcription options in the Settings panel:
- **Language Detection**: Auto-detect, Urdu, English, Hindi, Arabic
- **Translation**: Enable/disable with target language selection
- **Audio Processing**: Noise reduction and normalization
- **Model Size**: Tiny to Large (speed vs accuracy trade-off)

## Font Support

The application uses proper fonts for different languages:
- **Urdu**: Noto Nastaliq Urdu (Nastaliq style)
- **English**: Calibri (clean, readable)

## Troubleshooting

### Common Issues

1. **Model Download Fails**
   - Check internet connection
   - Ensure sufficient disk space
   - Try running with admin privileges

2. **Audio Processing Errors**
   - Install FFmpeg: `brew install ffmpeg` (macOS) or `apt install ffmpeg` (Ubuntu)
   - Check file format compatibility

3. **Frontend Not Loading**
   - Ensure backend is running on port 5000
   - Check browser console for errors
   - Verify CORS settings

4. **Translation Issues**
   - Check internet connection
   - Verify Google Translate service availability

### Performance Tips

- Use smaller model sizes for faster processing
- Disable translation for speed
- Process shorter files for testing
- Close other applications to free up memory

## Development

### Backend Development

```bash
# Run with debug mode
python app.py

# Install development dependencies
pip install -r requirements.txt
```

### Frontend Development

```bash
cd transcribing-system

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Check the troubleshooting section
- Review the API documentation
- Open an issue on GitHub

## Acknowledgments

- OpenAI Whisper for transcription models
- Google Translate for translation services
- React and Tailwind CSS for the frontend
- Flask for the backend API 