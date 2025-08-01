#!/usr/bin/env python3
"""
Flask API Backend for Bilingual Transcription System
Wraps the existing transcription logic for web interface
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import tempfile
import json
import traceback
from werkzeug.utils import secure_filename
import threading
import queue
import uuid
from datetime import datetime

# Import the transcription system
from bilingual_transcriber_gui import TranscriptionSystem, DependencyInstaller

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
SESSIONS_FOLDER = 'sessions'  # New folder for session storage
ALLOWED_EXTENSIONS = {'mp3', 'mp4', 'wav', 'm4a', 'avi', 'mov', 'mkv', 'flv', 'webm'}
MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Create folders if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(SESSIONS_FOLDER, exist_ok=True)

# Global transcription system instance
transcription_system = None
progress_queue = queue.Queue()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def progress_callback(message):
    """Callback for progress updates"""
    progress_queue.put({
        'type': 'progress',
        'message': message
    })

def save_session_to_storage(session_data):
    """Save session data to server storage"""
    try:
        session_id = session_data.get('id', str(uuid.uuid4()))
        session_file = os.path.join(SESSIONS_FOLDER, f"{session_id}.json")
        
        # Add metadata
        session_data['saved_at'] = datetime.now().isoformat()
        
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)
        
        # Add file size after writing
        session_data['file_size'] = os.path.getsize(session_file)
        
        return True
    except Exception as e:
        print(f"Error saving session: {e}")
        return False

def load_session_from_storage(session_id):
    """Load session data from server storage"""
    try:
        session_file = os.path.join(SESSIONS_FOLDER, f"{session_id}.json")
        if os.path.exists(session_file):
            with open(session_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    except Exception as e:
        print(f"Error loading session: {e}")
        return None

def get_all_sessions():
    """Get all saved sessions from storage"""
    try:
        print(f"Scanning sessions folder: {SESSIONS_FOLDER}")
        sessions = []
        if os.path.exists(SESSIONS_FOLDER):
            for filename in os.listdir(SESSIONS_FOLDER):
                if filename.endswith('.json'):
                    session_id = filename.replace('.json', '')
                    print(f"Found session file: {filename}")
                    session_data = load_session_from_storage(session_id)
                    if session_data:
                        sessions.append(session_data)
                        print(f"Loaded session: {session_data.get('fileName', 'Unknown')}")
                    else:
                        print(f"Failed to load session: {session_id}")
        else:
            print(f"Sessions folder does not exist: {SESSIONS_FOLDER}")
        
        # Sort by timestamp (newest first)
        sessions.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        print(f"Total sessions loaded: {len(sessions)}")
        return sessions
    except Exception as e:
        print(f"Error getting sessions: {e}")
        return []

def cleanup_old_sessions(max_sessions=50):
    """Clean up old sessions, keeping only the most recent ones"""
    try:
        sessions = get_all_sessions()
        if len(sessions) > max_sessions:
            # Keep only the most recent sessions
            sessions_to_keep = sessions[:max_sessions]
            sessions_to_delete = sessions[max_sessions:]
            
            for session in sessions_to_delete:
                session_id = session.get('id')
                if session_id:
                    session_file = os.path.join(SESSIONS_FOLDER, f"{session_id}.json")
                    if os.path.exists(session_file):
                        os.remove(session_file)
                        print(f"Deleted old session: {session_id}")
            
            print(f"Cleaned up {len(sessions_to_delete)} old sessions")
    except Exception as e:
        print(f"Error cleaning up sessions: {e}")

def initialize_transcription_system():
    """Initialize the transcription system with enhanced error handling"""
    global transcription_system
    try:
        print("Starting transcription system initialization...")
        
        # Check system resources first
        try:
            import psutil
            import shutil
            
            # Check disk space
            total, used, free = shutil.disk_usage('.')
            free_gb = free / (1024**3)
            print(f"Available disk space: {free_gb:.1f}GB")
            
            if free_gb < 5.0:  # Less than 5GB
                print("⚠️ Warning: Low disk space detected")
            
            # Check memory
            memory = psutil.virtual_memory()
            available_gb = memory.available / (1024**3)
            print(f"Available memory: {available_gb:.1f}GB")
            
            if available_gb < 4.0:  # Less than 4GB
                print("⚠️ Warning: Low memory detected")
                
        except ImportError:
            print("⚠️ psutil not available, skipping system checks")
        except Exception as e:
            print(f"⚠️ System check failed: {str(e)}")
        
        # Start background initialization with enhanced error handling
        def background_init():
            try:
                print("Background: Installing dependencies...")
                installer = DependencyInstaller(progress_callback)
                installer.install_all_dependencies()
                
                print("Background: Initializing transcription system...")
                global transcription_system
                
                # Try with medium model first, fallback to smaller if needed
                try:
                    transcription_system = TranscriptionSystem(
                        model_size="medium",
                        progress_callback=progress_callback
                    )
                    print("Background: Transcription system initialized successfully with medium model!")
                except Exception as model_error:
                    print(f"Medium model failed: {str(model_error)}")
                    print("Trying with small model...")
                    
                    try:
                        transcription_system = TranscriptionSystem(
                            model_size="small",
                            progress_callback=progress_callback
                        )
                        print("Background: Transcription system initialized successfully with small model!")
                    except Exception as small_model_error:
                        print(f"Small model also failed: {str(small_model_error)}")
                        print("Trying with base model...")
                        
                        transcription_system = TranscriptionSystem(
                            model_size="base",
                            progress_callback=progress_callback
                        )
                        print("Background: Transcription system initialized successfully with base model!")
                        
            except Exception as e:
                print(f"Background initialization error: {str(e)}")
                print(f"Traceback: {traceback.format_exc()}")
        
        # Start background thread
        init_thread = threading.Thread(target=background_init, daemon=True)
        init_thread.start()
        
        print("Transcription system initialization started in background")
        return True
    except Exception as e:
        print(f"Error in initialization setup: {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        return False

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'transcription_system_ready': transcription_system is not None,
        'message': 'Backend is running',
        'system_status': 'ready' if transcription_system is not None else 'initializing'
    })

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get detailed system status"""
    return jsonify({
        'transcription_system_ready': transcription_system is not None,
        'system_status': 'ready' if transcription_system is not None else 'initializing',
        'message': 'Transcription system is ready' if transcription_system is not None else 'Transcription system is still initializing'
    })

@app.route('/api/system-info', methods=['GET'])
def get_system_info():
    """Get detailed system information including disk space and memory"""
    try:
        import psutil
        import shutil
        
        # Get disk space
        total, used, free = shutil.disk_usage('.')
        disk_space = {
            'total': total / (1024**3),
            'used': used / (1024**3),
            'available': free / (1024**3),
            'percentage': (used / total) * 100
        }
        
        # Get memory info
        memory = psutil.virtual_memory()
        memory_info = {
            'total': memory.total / (1024**3),
            'used': memory.used / (1024**3),
            'available': memory.available / (1024**3),
            'percentage': memory.percent
        }
        
        # Get model status
        model_status = 'unknown'
        loading_progress = ''
        
        if transcription_system is not None:
            model_status = 'ready'
            if hasattr(transcription_system, 'transcription_engine'):
                if hasattr(transcription_system.transcription_engine, 'is_loading'):
                    if transcription_system.transcription_engine.is_loading:
                        model_status = 'loading'
                        loading_progress = 'Model is currently loading...'
        else:
            model_status = 'initializing'
            loading_progress = 'Transcription system is being initialized...'
        
        return jsonify({
            'diskSpace': disk_space,
            'memory': memory_info,
            'modelStatus': model_status,
            'loadingProgress': loading_progress
        })
        
    except ImportError:
        return jsonify({
            'error': 'psutil not available',
            'diskSpace': None,
            'memory': None,
            'modelStatus': 'unknown',
            'loadingProgress': 'System monitoring not available'
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'diskSpace': None,
            'memory': None,
            'modelStatus': 'error',
            'loadingProgress': f'Error: {str(e)}'
        })

@app.route('/api/initialize', methods=['POST'])
def initialize():
    """Initialize the transcription system"""
    try:
        print("Received initialization request...")
        success = initialize_transcription_system()
        
        response_data = {
            'success': success,
            'message': 'Transcription system initialized successfully' if success else 'Failed to initialize transcription system'
        }
        
        print(f"Initialization result: {response_data}")
        return jsonify(response_data)
    except Exception as e:
        error_msg = f"Initialization error: {str(e)}"
        print(error_msg)
        print(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'error': error_msg
        }), 500

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'filepath': filepath,
            'message': 'File uploaded successfully'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/transcribe', methods=['POST'])
def transcribe():
    """Transcribe uploaded file"""
    try:
        data = request.get_json()
        filepath = data.get('filepath')
        language = data.get('language')
        noise_reduction = data.get('noise_reduction', True)
        normalize_audio = data.get('normalize_audio', True)
        enable_speaker_diarization = data.get('enable_speaker_diarization', True)  # Phase 1 enhancement
        model_size = data.get('modelSize', 'medium')  # <-- NEW: get model size from request
        # Handle auto-detect language
        if language == 'auto':
            language = None
        if not filepath or not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        global transcription_system
        # Re-initialize if model_size is different
        if transcription_system is None or getattr(transcription_system.transcription_engine, 'model_size', 'medium') != model_size:
            transcription_system = TranscriptionSystem(
                model_size=model_size,
                progress_callback=progress_callback
            )
        if transcription_system is None:
            return jsonify({
                'success': False,
                'error': 'Transcription system is still initializing. Please wait a moment and try again.',
                'status': 'initializing',
                'message': 'The transcription system is loading models in the background. This may take a few minutes on first run.'
            }), 503
        # Clear progress queue
        while not progress_queue.empty():
            progress_queue.get()
        # Start transcription in a separate thread
        def transcribe_thread():
            try:
                print(f"Starting transcription for file: {filepath}")
                print(f"Language: {language}")
                result = transcription_system.transcribe_file(
                    file_path=filepath,
                    language=language,
                    noise_reduction=noise_reduction,
                    normalize_audio=normalize_audio,
                    enable_speaker_diarization=enable_speaker_diarization
                )
                print(f"Transcription result: {result}")
                print(f"Result success: {result.get('success')}")
                print(f"Result transcription: {result.get('transcription')}")
                # Flatten the result structure for frontend compatibility with Phase 1 enhancements
                if result.get('success') and result.get('transcription'):
                    flattened_result = {
                        'success': True,
                        'plain_text': result['transcription'].get('plain_text', ''),
                        'timestamped_text': result['transcription'].get('timestamped_text', ''),
                        'srt_subtitles': result['transcription'].get('srt_subtitles', ''),
                        'segments': result.get('segments', []),
                        'metadata': result.get('metadata', {}),
                        'raw_result': result.get('raw_result', {}),
                        # Phase 1 enhancements
                        'speaker_segments': result.get('speaker_segments', []),
                        'analytics': result.get('analytics', {}),
                        'json': result['transcription'].get('json', ''),
                        'xml': result['transcription'].get('xml', ''),
                        'vtt': result['transcription'].get('vtt', ''),
                        'csv': result['transcription'].get('csv', ''),
                        'markdown': result['transcription'].get('markdown', ''),
                        'ebu_stl': result['transcription'].get('ebu_stl', ''),
                        'speaker_annotated_text': result['transcription'].get('speaker_annotated_text', ''),
                        'speaker_annotated_srt': result['transcription'].get('speaker_annotated_srt', '')
                    }
                else:
                    flattened_result = result
                progress_queue.put({
                    'type': 'complete',
                    'result': flattened_result
                })
            except Exception as e:
                progress_queue.put({
                    'type': 'error',
                    'error': str(e)
                })
        thread = threading.Thread(target=transcribe_thread)
        thread.start()
        return jsonify({
            'success': True,
            'message': 'Transcription started',
            'job_id': 'transcription_job'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/progress', methods=['GET'])
def get_progress():
    """Get progress updates"""
    try:
        messages = []
        while not progress_queue.empty():
            try:
                message = progress_queue.get_nowait()
                messages.append(message)
            except queue.Empty:
                break
        
        return jsonify({
            'messages': messages
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/translate', methods=['POST'])
def translate_text():
    """Translate existing text"""
    try:
        data = request.get_json()
        text = data.get('text')
        target_language = data.get('target_language', 'en')
        source_language = data.get('source_language')
        segments = data.get('segments', [])
        
        if not text and not segments:
            return jsonify({'error': 'No text or segments provided'}), 400
        
        if transcription_system is None:
            return jsonify({'error': 'Translation system not initialized'}), 500
        
        # Clear progress queue
        while not progress_queue.empty():
            progress_queue.get()
        
        # Start translation in a separate thread
        def translate_thread():
            try:
                print(f"Starting translation to: {target_language}")
                
                if segments:
                    # Translate segments with timestamps
                    translated_segments = transcription_system.translation_engine.translate_segments(
                        segments, 
                        target_language=target_language,
                        source_language=source_language
                    )
                    
                    # Format outputs
                    translated_text = transcription_system.formatter.format_translated_text(translated_segments)
                    timestamped_translated_text = transcription_system.formatter.format_timestamped_translated_text(translated_segments)
                    bilingual_text = transcription_system.formatter.format_bilingual_text(segments, translated_segments)
                    bilingual_srt = transcription_system.formatter.format_bilingual_srt(segments, translated_segments)
                    
                    # Format bilingual segments for frontend
                    bilingual_segments = []
                    for orig_seg, trans_seg in zip(segments, translated_segments):
                        bilingual_segments.append({
                            'start': orig_seg['start'],
                            'end': orig_seg['end'],
                            'original': orig_seg['text'],
                            'translated': trans_seg['translated_text']
                        })
                    
                    # Format translated segments for frontend compatibility
                    formatted_translated_segments = []
                    for seg in translated_segments:
                        formatted_translated_segments.append({
                            'start': seg['start'],
                            'end': seg['end'],
                            'text': seg['translated_text']
                        })
                    
                    result = {
                        'success': True,
                        'translated_text': translated_text,
                        'timestamped_translated_text': timestamped_translated_text,
                        'bilingual_text': bilingual_text,
                        'bilingual_srt': bilingual_srt,
                        'translated_segments': translated_segments,
                        'bilingual_segments': bilingual_segments,
                        # Add frontend-compatible data
                        'segments': formatted_translated_segments,
                        'srt_subtitles': bilingual_srt,
                        'source_language': source_language,
                        'target_language': target_language
                    }
                else:
                    # Translate plain text
                    result = transcription_system.translate_existing_text(
                        text=text,
                        target_language=target_language,
                        source_language=source_language
                    )
                
                progress_queue.put({
                    'type': 'complete',
                    'result': result
                })
            except Exception as e:
                progress_queue.put({
                    'type': 'error',
                    'error': str(e)
                })
        
        thread = threading.Thread(target=translate_thread)
        thread.start()
        
        return jsonify({
            'success': True,
            'message': 'Translation started',
            'job_id': 'translation_job'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/<format>', methods=['POST'])
def download_result(format):
    """Download transcription result in specified format"""
    try:
        data = request.get_json()
        result = data.get('result')
        
        if not result:
            return jsonify({'error': 'No result data provided'}), 400
        
        # Create temporary file with Phase 1 enhanced formats
        with tempfile.NamedTemporaryFile(mode='w', suffix=f'.{format}', delete=False, encoding='utf-8') as f:
            if format == 'txt':
                f.write(result.get('plain_text', ''))
            elif format == 'srt':
                f.write(result.get('srt_subtitles', ''))
            elif format == 'json':
                f.write(result.get('json', ''))
            elif format == 'xml':
                f.write(result.get('xml', ''))
            elif format == 'vtt':
                f.write(result.get('vtt', ''))
            elif format == 'csv':
                f.write(result.get('csv', ''))
            elif format == 'md':
                f.write(result.get('markdown', ''))
            elif format == 'stl':
                f.write(result.get('ebu_stl', ''))
            elif format == 'speaker_txt':
                f.write(result.get('speaker_annotated_text', ''))
            elif format == 'speaker_srt':
                f.write(result.get('speaker_annotated_srt', ''))
            elif format == 'docx':
                # For docx, we'll need to implement proper formatting
                f.write(result.get('plain_text', ''))
            else:
                return jsonify({'error': f'Unsupported format: {format}'}), 400
            
            temp_path = f.name
        
        return send_file(temp_path, as_attachment=True, download_name=f'transcription.{format}')
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/cleanup', methods=['POST'])
def cleanup():
    """Clean up temporary files"""
    try:
        data = request.get_json()
        filepath = data.get('filepath')
        
        if filepath and os.path.exists(filepath):
            os.remove(filepath)
        
        return jsonify({'success': True, 'message': 'Cleanup completed'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/session/clear', methods=['POST'])
def clear_session():
    """Clear current session and clean up files"""
    try:
        data = request.get_json()
        filepath = data.get('filepath')
        
        # Clean up uploaded file if provided
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except Exception as e:
                print(f"Warning: Could not remove file {filepath}: {e}")
        
        # Clear progress queue
        while not progress_queue.empty():
            progress_queue.get()
        
        return jsonify({
            'success': True, 
            'message': 'Session cleared successfully'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/session/status', methods=['GET'])
def get_session_status():
    """Get current session status"""
    try:
        return jsonify({
            'success': True,
            'transcription_system_ready': transcription_system is not None,
            'system_status': 'ready' if transcription_system is not None else 'initializing',
            'message': 'Session status retrieved successfully'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sessions/save', methods=['POST'])
def save_session():
    """Save session data to server storage"""
    try:
        data = request.get_json()
        session_data = data.get('session')
        
        print(f"Received session save request: {session_data.get('fileName', 'Unknown') if session_data else 'No data'}")
        
        if not session_data:
            print("Error: No session data provided")
            return jsonify({'error': 'No session data provided'}), 400
        
        # Ensure session has an ID
        if 'id' not in session_data:
            session_data['id'] = str(uuid.uuid4())
        
        print(f"Saving session with ID: {session_data['id']}")
        
        # Save to storage
        success = save_session_to_storage(session_data)
        
        if success:
            print(f"Session saved successfully: {session_data['id']}")
            # Clean up old sessions periodically
            cleanup_old_sessions()
            return jsonify({
                'success': True,
                'message': 'Session saved successfully',
                'session_id': session_data['id']
            })
        else:
            print(f"Failed to save session: {session_data['id']}")
            return jsonify({'error': 'Failed to save session'}), 500
    
    except Exception as e:
        print(f"Error in save_session: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sessions/list', methods=['GET'])
def list_sessions():
    """Get all saved sessions"""
    try:
        print("Received request to list sessions")
        sessions = get_all_sessions()
        print(f"Found {len(sessions)} sessions")
        return jsonify({
            'success': True,
            'sessions': sessions,
            'total': len(sessions)
        })
    except Exception as e:
        print(f"Error in list_sessions: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sessions/<session_id>', methods=['GET'])
def get_session(session_id):
    """Get a specific session by ID"""
    try:
        session_data = load_session_from_storage(session_id)
        if session_data:
            return jsonify({
                'success': True,
                'session': session_data
            })
        else:
            return jsonify({'error': 'Session not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sessions/<session_id>', methods=['DELETE'])
def delete_session(session_id):
    """Delete a specific session"""
    try:
        session_file = os.path.join(SESSIONS_FOLDER, f"{session_id}.json")
        if os.path.exists(session_file):
            os.remove(session_file)
            return jsonify({
                'success': True,
                'message': 'Session deleted successfully'
            })
        else:
            return jsonify({'error': 'Session not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sessions/cleanup', methods=['POST'])
def cleanup_sessions():
    """Clean up old sessions"""
    try:
        data = request.get_json()
        max_sessions = data.get('max_sessions', 50)
        
        cleanup_old_sessions(max_sessions)
        
        return jsonify({
            'success': True,
            'message': f'Cleanup completed. Keeping {max_sessions} most recent sessions.'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Don't initialize on startup - let it initialize on first request
    print("Starting Flask server...")
    print("Transcription system will initialize on first request")
    
    app.run(debug=True, host='0.0.0.0', port=5000) 