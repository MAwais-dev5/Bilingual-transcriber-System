# Bilingual Transcription System
## National Assembly of Pakistan

A comprehensive, enterprise-grade bilingual transcription and translation system designed for the National Assembly of Pakistan. This system provides advanced audio/video transcription capabilities with support for Urdu and English languages, featuring server-side session management, real-time processing, and professional export options.

## 🚀 Features

### Core Transcription Capabilities
- **Multi-format Support**: MP3, MP4, WAV, M4A, AVI, MOV, MKV, FLV, WEBM
- **Bilingual Processing**: Urdu and English language support
- **Auto Language Detection**: Intelligent language identification
- **High Accuracy**: Advanced AI models for precise transcription
- **Real-time Processing**: Live progress monitoring and status updates

### Advanced Audio Processing
- **Noise Reduction**: Automatic audio enhancement and cleaning
- **Audio Normalization**: Consistent volume levels across recordings
- **Speaker Diarization**: Automatic speaker identification and separation
- **Multiple Model Sizes**: Base, Small, Medium models for different accuracy/speed needs

### Translation Services
- **Bilingual Translation**: Urdu ↔ English translation
- **Segment-based Translation**: Timestamp-preserved translations
- **Multiple Output Formats**: Plain text, SRT, bilingual formats
- **Context-aware Translation**: Maintains meaning and context

### Session Management System
- **Server-side Storage**: Persistent session history on server SSD/hard drive
- **Automatic Session Saving**: Sessions saved automatically upon completion
- **Session History**: Browse and manage previous transcription sessions
- **Cross-device Access**: Sessions accessible from any device/browser
- **Automatic Cleanup**: Smart management of old sessions (keeps last 50)

### Export & Download Options
- **Multiple Formats**: TXT, SRT, JSON, XML, VTT, CSV, Markdown, EBU-STL
- **Speaker Annotated**: Text with speaker identification
- **Bilingual Outputs**: Side-by-side original and translated text
- **Customizable Downloads**: Choose specific formats for different use cases

### Analytics & Insights
- **Transcription Analytics**: Word count, duration, language detection
- **Speaker Analysis**: Speaker identification and statistics
- **Processing Metrics**: Real-time performance monitoring
- **System Monitoring**: Resource usage and model status tracking

### Professional UI/UX
- **Modern Interface**: Clean, professional design for government use
- **Real-time Progress**: Live status updates during processing
- **Error Handling**: Graceful error recovery and user feedback
- **Responsive Design**: Works on desktop and mobile devices
- **Accessibility**: Designed for government accessibility standards

## 🏗️ System Architecture

### Backend (Python/Flask)
```
├── app.py                          # Main Flask application
├── bilingual_transcriber_gui.py    # Core transcription engine
├── uploads/                        # Temporary file storage
├── sessions/                       # Server-side session storage
└── requirements.txt                # Python dependencies
```

### Frontend (React/Vite)
```
transcribing-system/
├── src/
│   ├── components/                 # React components
│   │   ├── FileUpload.jsx         # File upload interface
│   │   ├── TranscriptionResults.jsx # Results display
│   │   ├── ProgressIndicator.jsx  # Progress monitoring
│   │   ├── AnalyticsDashboard.jsx # Analytics display
│   │   ├── ExportOptions.jsx      # Export functionality
│   │   ├── SettingsPanel.jsx      # Configuration panel
│   │   ├── SystemMonitor.jsx      # System monitoring
│   │   └── AboutModal.jsx         # About information
│   ├── services/
│   │   └── api.js                 # API communication
│   └── App.jsx                    # Main application
├── public/                        # Static assets
└── package.json                   # Node.js dependencies
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- 8GB+ RAM (for model loading)
- 10GB+ free disk space

### Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Start the Flask server
python app.py
```

### Frontend Setup
```bash
# Navigate to frontend directory
cd transcribing-system

# Install Node.js dependencies
npm install

# Start development server
npm run dev
```

### Production Deployment
```bash
# Build frontend for production
npm run build

# Serve with nginx or similar
# Backend runs on port 5000
# Frontend serves from build directory
```

## 📡 API Endpoints

### Core Transcription
- `POST /api/upload` - Upload media files
- `POST /api/transcribe` - Start transcription process
- `GET /api/progress` - Get real-time progress updates
- `POST /api/translate` - Translate transcribed text

### Session Management
- `POST /api/sessions/save` - Save session to server storage
- `GET /api/sessions/list` - List all saved sessions
- `GET /api/sessions/{id}` - Get specific session details
- `DELETE /api/sessions/{id}` - Delete specific session
- `POST /api/sessions/cleanup` - Clean up old sessions

### System Management
- `GET /api/health` - System health check
- `GET /api/status` - Transcription system status
- `GET /api/system-info` - Detailed system information
- `POST /api/initialize` - Initialize transcription system

### Export & Download
- `POST /api/download/{format}` - Download results in various formats
- `POST /api/cleanup` - Clean up temporary files

## 🔧 Configuration

### Model Settings
```javascript
{
  "modelSize": "medium",           // base, small, medium
  "language": "auto",              // auto, en, ur
  "noiseReduction": true,          // Enable/disable noise reduction
  "normalizeAudio": true,          // Enable/disable audio normalization
  "enableSpeakerDiarization": true // Enable/disable speaker identification
}
```

### Session Storage
```python
SESSIONS_FOLDER = 'sessions'       # Server storage location
MAX_SESSIONS = 50                  # Maximum sessions to keep
CLEANUP_INTERVAL = 24              # Hours between cleanup runs
```

## 📊 Session Management

### Server-Side Storage
- **Location**: `sessions/` folder on server
- **Format**: JSON files (`{session_id}.json`)
- **Persistence**: Survives server restarts and browser refreshes
- **Automatic Cleanup**: Keeps last 50 sessions by default

### Session Data Structure
```json
{
  "id": "session_1234567890_abc123",
  "timestamp": "2025-01-15T10:30:00.000Z",
  "fileName": "audio_file.mp3",
  "hasTranscription": true,
  "hasTranslation": true,
  "transcriptionText": "Preview text...",
  "translationText": "Preview translation...",
  "fileSize": 5242880,
  "duration": "2:30",
  "language": "English",
  "saved_at": "2025-01-15T10:35:00.000Z"
}
```

## 🎯 Use Cases

### Government Proceedings
- **Parliamentary Sessions**: Transcribe and translate legislative proceedings
- **Committee Meetings**: Document committee discussions and decisions
- **Public Hearings**: Record and translate public testimonies
- **Official Communications**: Process official audio/video communications

### Administrative Functions
- **Documentation**: Create official records of meetings and proceedings
- **Accessibility**: Provide transcripts for hearing-impaired individuals
- **Archival**: Maintain searchable records of government activities
- **Compliance**: Meet legal requirements for official record-keeping

### Multi-language Support
- **Bilingual Output**: Generate both Urdu and English versions
- **Cultural Sensitivity**: Maintain cultural context in translations
- **Official Language Support**: Support Pakistan's official languages
- **International Communication**: Facilitate international understanding

## 🔒 Security & Privacy

### Data Protection
- **Server-side Storage**: All data stored on secure government servers
- **No External APIs**: No data sent to third-party services
- **Local Processing**: All transcription and translation done locally
- **Temporary Files**: Uploaded files automatically cleaned up

### Access Control
- **Government Network**: Runs on secure government network infrastructure
- **User Authentication**: Can be integrated with government authentication systems
- **Audit Logging**: All operations logged for security compliance
- **Data Retention**: Configurable data retention policies

## 📈 Performance & Scalability

### System Requirements
- **Minimum**: 8GB RAM, 4-core CPU, 10GB storage
- **Recommended**: 16GB RAM, 8-core CPU, 50GB storage
- **Production**: 32GB RAM, 16-core CPU, 100GB+ storage

### Performance Metrics
- **Transcription Speed**: 1-3x real-time (depending on model size)
- **File Size Support**: Up to 500MB per file
- **Concurrent Users**: Supports multiple simultaneous users
- **Session Storage**: Unlimited sessions (with cleanup)

### Optimization Features
- **Model Caching**: Models loaded once and reused
- **Background Processing**: Non-blocking transcription operations
- **Memory Management**: Efficient memory usage for large files
- **Disk I/O Optimization**: Optimized file handling and storage

## 🛡️ Error Handling & Reliability

### Graceful Degradation
- **Network Issues**: Continues working with cached data
- **Model Failures**: Automatic fallback to smaller models
- **Storage Issues**: Graceful handling of disk space problems
- **Memory Issues**: Automatic cleanup and resource management

### Monitoring & Logging
- **System Monitoring**: Real-time resource usage tracking
- **Error Logging**: Comprehensive error tracking and reporting
- **Performance Metrics**: Detailed performance monitoring
- **User Activity**: Session and usage analytics

## 🔄 Maintenance & Updates

### Regular Maintenance
- **Session Cleanup**: Automatic cleanup of old sessions
- **Log Rotation**: Automatic log file management
- **Disk Space**: Monitoring and cleanup of temporary files
- **Model Updates**: Periodic model updates for improved accuracy

### Backup & Recovery
- **Session Backup**: Regular backup of session data
- **Configuration Backup**: Backup of system configurations
- **Disaster Recovery**: Comprehensive recovery procedures
- **Data Integrity**: Checksums and validation for data integrity

## 📚 Documentation

### User Guides
- `SETUP_GUIDE.md` - Complete setup instructions
- `MODEL_LOADING_GUIDE.md` - Model installation and configuration
- `SERVER_REQUIREMENTS.md` - Server specifications and requirements
- `SESSION_STORAGE_GUIDE.md` - Session management documentation

### Technical Documentation
- API documentation with all endpoints
- Component documentation for frontend
- Backend architecture documentation
- Deployment and configuration guides

## 🤝 Support & Development

### Government Support
- **Technical Support**: Dedicated support for government users
- **Training**: User training and system familiarization
- **Customization**: Custom features for specific government needs
- **Integration**: Integration with existing government systems

### Development Team
- **Developers**: Karan Kumar, Muhammad Awais
- **Backend Development**: Python/Flask expertise
- **Frontend Development**: React/JavaScript expertise
- **AI/ML Integration**: Transcription and translation expertise

## 📄 License & Compliance

© 2025 [Your Company/Organization Name]. All rights reserved.
This software is proprietary and confidential. Unauthorized use, duplication, or distribution is strictly prohibited.

### Government Compliance
- **Official Use**: Approved for government use
- **Data Sovereignty**: All data remains within Pakistan
- **Security Standards**: Meets government security requirements
- **Audit Compliance**: Supports government audit requirements

### Technical Standards
- **Web Standards**: Compliant with modern web standards
- **Accessibility**: WCAG 2.1 AA compliance
- **Security**: OWASP security guidelines
- **Performance**: Government performance standards

## 🎯 Roadmap & Future Enhancements

### Planned Features
- **Database Integration**: SQL database for better session management
- **User Management**: Multi-user support with roles and permissions
- **Advanced Analytics**: Detailed analytics and reporting
- **API Integration**: Integration with other government systems

### Scalability Improvements
- **Microservices**: Modular architecture for better scalability
- **Load Balancing**: Support for multiple server instances
- **Caching**: Advanced caching for improved performance
- **CDN Integration**: Content delivery network integration

## 👥 Contributors

- **Karan Kumar** – AI Full Stack Web Developer
  -- Email: karankumar.bscsf22@iba-suk.edu.pk
- **Muhammad Awais** – AI Developer
  -- Email: muhammadawais.bscsf22@iba-suk.edu.pk

---

**© 2025 National Assembly of Pakistan. All rights reserved.**

This system is developed specifically for the National Assembly of Pakistan and is designed to meet the unique requirements of government transcription and translation services. 