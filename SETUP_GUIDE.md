# Quick Setup Guide

## 🚀 Quick Start (Windows)

### Option 1: Automated Setup
1. Double-click `setup.bat` to install all dependencies
2. Double-click `start.bat` to start both servers
3. Open http://localhost:5173 in your browser

### Option 2: Manual Setup

#### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### 2. Install Node.js Dependencies
```bash
cd transcribing-system
npm install --legacy-peer-deps
```

#### 3. Start Backend
```bash
python app.py
```

#### 4. Start Frontend (in new terminal)
```bash
cd transcribing-system
npm run dev
```

#### 5. Open Application
Navigate to http://localhost:5173

## 🧪 Test Backend
```bash
python test_backend.py
```

## 📁 Project Structure
```
transcriber/
├── app.py                          # Flask backend
├── bilingual_transcriber_gui.py    # Core logic
├── requirements.txt                # Python deps
├── setup.bat                      # Windows setup
├── start.bat                      # Windows startup
├── test_backend.py                # Backend test
└── transcribing-system/           # React frontend
    ├── src/components/            # UI components
    ├── src/services/              # API services
    └── package.json               # Node.js deps
```

## 🎯 Features Implemented

### Backend (Flask API)
- ✅ File upload handling
- ✅ Transcription processing
- ✅ Real-time progress updates
- ✅ Translation support
- ✅ Multiple output formats
- ✅ Error handling

### Frontend (React)
- ✅ Modern, responsive UI
- ✅ Drag & drop file upload
- ✅ Real-time progress display
- ✅ Settings configuration
- ✅ Results display with tabs
- ✅ Download functionality
- ✅ Proper font handling (Urdu/English)

### Key Components
- **FileUpload**: Drag & drop interface
- **ProgressIndicator**: Real-time progress
- **SettingsPanel**: Configuration options
- **TranscriptionResults**: Multi-format display
- **API Service**: Backend communication

## 🎨 UI Features
- Professional gradient background
- Card-based layout
- Responsive design
- Toast notifications
- Loading states
- Error handling
- Proper Urdu font (Nastaliq)
- English font (Calibri)

## 🔧 Configuration Options
- Language detection (Auto/Urdu/English/Hindi/Arabic)
- Translation settings
- Audio processing (noise reduction, normalization)
- Model size selection
- Output format preferences

## 📱 Supported Formats
- **Audio**: MP3, WAV, M4A, AAC, OGG
- **Video**: MP4, AVI, MOV, MKV, FLV, WEBM
- **Output**: TXT, SRT, Bilingual

## 🚨 Troubleshooting

### Common Issues
1. **Port conflicts**: Change ports in app.py and vite.config.js
2. **Dependency errors**: Use `--legacy-peer-deps` for npm install
3. **Model download fails**: Check internet connection
4. **FFmpeg missing**: Install FFmpeg system-wide

### Performance Tips
- Use smaller models for faster processing
- Disable translation for speed
- Close other applications
- Use SSD storage

## 🎉 Ready to Use!
The system is now fully functional with:
- Professional web interface
- Complete backend integration
- Real-time processing
- Multi-language support
- Download capabilities
- Error handling

Start transcribing your audio and video files! 