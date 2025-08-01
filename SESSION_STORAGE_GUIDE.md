# Server-Side Session Storage Guide

## Overview

The Bilingual Transcription System now uses **server-side storage** for session history, providing persistent session management that survives browser refreshes, server restarts, and cross-device access.

## How It Works

### Storage Location
- **Server Storage**: Sessions are stored in the `sessions/` folder on the server
- **File Format**: Each session is saved as a JSON file (`{session_id}.json`)
- **Automatic Cleanup**: Old sessions are automatically cleaned up (keeps last 50 sessions by default)

### Session Data Structure
```json
{
  "id": "session_1234567890_abc123",
  "timestamp": "2025-01-15T10:30:00.000Z",
  "fileName": "audio_file.mp3",
  "hasTranscription": true,
  "hasTranslation": true,
  "transcriptionText": "First 100 characters of transcription...",
  "translationText": "First 100 characters of translation...",
  "fileSize": 5242880,
  "duration": "2:30",
  "language": "English",
  "saved_at": "2025-01-15T10:35:00.000Z"
}
```

## API Endpoints

### Save Session
```http
POST /api/sessions/save
Content-Type: application/json

{
  "session": {
    "id": "session_id",
    "timestamp": "2025-01-15T10:30:00.000Z",
    "fileName": "audio_file.mp3",
    "hasTranscription": true,
    "hasTranslation": false,
    "transcriptionText": "Preview text...",
    "translationText": "",
    "fileSize": 5242880,
    "duration": "2:30",
    "language": "English"
  }
}
```

### List All Sessions
```http
GET /api/sessions/list
```

### Get Specific Session
```http
GET /api/sessions/{session_id}
```

### Delete Session
```http
DELETE /api/sessions/{session_id}
```

### Cleanup Old Sessions
```http
POST /api/sessions/cleanup
Content-Type: application/json

{
  "max_sessions": 50
}
```

## Frontend Integration

### Automatic Session Saving
- Sessions are automatically saved when you complete a transcription or translation
- No manual intervention required
- Sessions include metadata like file size, duration, and language

### Session History UI
- Access via "History" button in Session Management panel
- Shows all sessions from server storage
- Displays session metadata and previews
- Options to load or delete sessions

### Session Loading
- Sessions are loaded from server on app startup
- Real-time refresh from server storage
- Fallback to empty state if server is unavailable

## Benefits

### ✅ **Persistence**
- Sessions survive browser refreshes and tab closures
- Sessions persist across server restarts
- No data loss due to browser limitations

### ✅ **Centralized Storage**
- All sessions stored on server
- Accessible from any device/browser
- No localStorage size limitations

### ✅ **Automatic Management**
- Automatic cleanup of old sessions
- Configurable retention policy
- Server-side storage optimization

### ✅ **Professional Features**
- Session metadata tracking
- File size and duration information
- Language detection results
- Timestamp tracking

## Configuration

### Storage Location
```python
SESSIONS_FOLDER = 'sessions'  # Server folder for session storage
```

### Cleanup Settings
```python
def cleanup_old_sessions(max_sessions=50):
    # Keeps only the most recent 50 sessions by default
```

### File Structure
```
sessions/
├── session_1234567890_abc123.json
├── session_1234567891_def456.json
└── session_1234567892_ghi789.json
```

## Error Handling

### Graceful Degradation
- If server storage fails, sessions fall back to in-memory storage
- UI shows appropriate error messages
- App continues to function normally

### Backup Strategy
- Sessions are saved immediately when completed
- Automatic retry on save failures
- Console logging for debugging

## Security Considerations

### File Access
- Session files are stored in server directory
- Access controlled by server permissions
- No direct web access to session files

### Data Privacy
- Session data includes only metadata and previews
- Full transcription/translation data not stored in sessions
- Sensitive data remains in temporary storage only

## Monitoring

### Server Logs
- Session save/load operations are logged
- Cleanup operations are logged
- Error conditions are logged with details

### Storage Metrics
- Track number of sessions stored
- Monitor storage space usage
- Cleanup operation statistics

## Future Enhancements

### Potential Improvements
- Database storage for better querying
- Session sharing between users
- Export/import session functionality
- Session tagging and categorization
- Advanced search and filtering

### Scalability
- Configurable storage limits
- Compression for large session data
- Distributed storage for high availability
- Backup and recovery procedures 