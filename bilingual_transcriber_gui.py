#!/usr/bin/env python3
"""
National Assembly of Pakistan - Bilingual Transcription System
Desktop Application with Automated Dependencies Installation

Author: Karan Kumar
Version: 1.0
"""

import sys
import os
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from tkinter import font as tkfont
from pathlib import Path
import tempfile
import datetime
import json
import traceback
import ffmpeg
import queue
import time

# Import core modules
try:
    import whisper
    import numpy as np
    import librosa
    import soundfile as sf
    from pydub import AudioSegment
    import noisereduce as nr
    from docx import Document
    from googletrans import Translator
    googletrans = True
except ImportError as e:
    print(f"Some modules not available: {e}")
    whisper = None
    np = None
    librosa = None
    sf = None
    AudioSegment = None
    nr = None
    Document = None
    Translator = None
    googletrans = False

# ================================================================
# SECTION 1: DEPENDENCY MANAGEMENT
# ================================================================

class DependencyInstaller:
    """Handle installation of required and optional packages"""

    REQUIRED_PACKAGES = [
        'soundfile',
        'numpy',
        'ffmpeg-python',
        'googletrans==3.1.0a0',
        'librosa',
        'pydub',
        'noisereduce'
    ]
    
    OPTIONAL_PACKAGES = [
        'pyannote.audio',
        'resemblyzer'
    ]
    
    def __init__(self, progress_callback=None):
        self.progress_callback = progress_callback
        self.installed_packages = set()
    
    def log_progress(self, message):
        """Log progress message"""
        if self.progress_callback:
            self.progress_callback(message)
        print(message)
    
    def check_package(self, package_name):
        """Check if a package is installed"""
        try:
            # Special case for ffmpeg-python
            if package_name == "ffmpeg-python":
                import ffmpeg
            else:
                __import__(package_name.replace('-', '_'))
            return True
        except ImportError:
            return False
    
    def install_package(self, package_name):
        """Install a single package"""
        try:
            self.log_progress(f"Installing {package_name}...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", package_name, "--quiet"
            ])
            self.installed_packages.add(package_name)
            self.log_progress(f"✅ {package_name} installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            self.log_progress(f"❌ Failed to install {package_name}: {str(e)}")
            return False
    
    def install_all_dependencies(self):
        """Install all required dependencies"""
        self.log_progress("🔧 Checking and installing dependencies...")
        
        success_count = 0
        total_packages = len(self.REQUIRED_PACKAGES)
        
        for i, package in enumerate(self.REQUIRED_PACKAGES):
            if self.progress_callback:
                progress = (i / total_packages) * 100
                self.progress_callback(f"Installing dependencies... {progress:.0f}%")
            
            if not self.check_package(package):
                if self.install_package(package):
                    success_count += 1
            else:
                self.log_progress(f"✅ {package} already installed")
                success_count += 1
        
        # Try to install optional packages
        for package in self.OPTIONAL_PACKAGES:
            if not self.check_package(package):
                self.install_package(package)
        
        if success_count == total_packages:
            self.log_progress("✅ All required dependencies installed successfully!")
            return True
        else:
            self.log_progress(f"⚠️ {total_packages - success_count} packages failed to install")
            return False

# ================================================================
# SECTION 2: IMPORT CORE MODULES (AFTER INSTALLATION)
# ================================================================

def import_core_modules():
    """Import core modules after installation"""
    global whisper, np, librosa, sf, AudioSegment, nr, Document, ffmpeg, googletrans
    try:
        import whisper
        import numpy as np
        import librosa
        import soundfile as sf
        from pydub import AudioSegment
        import noisereduce as nr
        from docx import Document
        import ffmpeg
        # Translation modules
        try:
            from googletrans import Translator
            googletrans = True
        except ImportError:
            googletrans = False
        return True
    except ImportError as e:
        print(f"Failed to import modules: {e}")
        traceback.print_exc()
        return False

# ================================================================
# SECTION 3: TRANSCRIPTION CORE CLASSES
# ================================================================

class AudioPreprocessor:
    """Handle audio/video preprocessing for transcription"""

    def __init__(self):
        self.supported_video_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv']
        self.supported_audio_formats = ['.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac']

    def extract_audio_from_video(self, video_path, output_path=None):
        """Extract audio from video file using ffmpeg-python"""
        try:
            if output_path is None:
                output_path = video_path.rsplit('.', 1)[0] + '_extracted.wav'
            (
                ffmpeg
                .input(video_path)
                .output(output_path, acodec='pcm_s16le', ac=1, ar='16000')
                .run(overwrite_output=True, quiet=True)
            )
            return output_path
        except Exception as e:
            raise Exception(f"Error extracting audio from video with ffmpeg: {str(e)}")

    def convert_to_wav(self, audio_path, target_sr=16000):
        """Convert audio to WAV format with target sample rate"""
        try:
            # Use librosa for more reliable audio loading
            audio_data, original_sr = librosa.load(audio_path, sr=None, mono=True)
            
            # Resample if needed
            if original_sr != target_sr:
                audio_data = librosa.resample(audio_data, orig_sr=original_sr, target_sr=target_sr)
            
            # Ensure audio is mono and has proper length
            if len(audio_data.shape) > 1:
                audio_data = np.mean(audio_data, axis=1)
            
            # Normalize audio to prevent issues
            if np.max(np.abs(audio_data)) > 0:
                audio_data = audio_data / np.max(np.abs(audio_data)) * 0.95
            
            # Ensure minimum length
            min_samples = target_sr * 0.1  # At least 0.1 seconds
            if len(audio_data) < min_samples:
                # Pad with silence
                padding = np.zeros(int(min_samples - len(audio_data)))
                audio_data = np.concatenate([audio_data, padding])
            
            output_path = audio_path.rsplit('.', 1)[0] + '_processed.wav'
            sf.write(output_path, audio_data, target_sr, subtype='PCM_16')
            
            print(f"Audio converted: {len(audio_data)} samples, {target_sr} Hz")
            return output_path
            
        except Exception as e:
            print(f"Warning: Librosa conversion failed, trying pydub: {str(e)}")
            # Fallback to pydub
            try:
                audio = AudioSegment.from_file(audio_path)
                audio = audio.set_channels(1)
                audio = audio.set_frame_rate(target_sr)
                
                output_path = audio_path.rsplit('.', 1)[0] + '_processed.wav'
                audio.export(output_path, format="wav")
                
                return output_path
            except Exception as e2:
                raise Exception(f"Error converting audio: {str(e2)}")

    def reduce_noise(self, audio_path):
        """Apply noise reduction to audio"""
        try:
            data, rate = librosa.load(audio_path, sr=None)
            reduced_noise = nr.reduce_noise(y=data, sr=rate)
            
            output_path = audio_path.rsplit('.', 1)[0] + '_denoised.wav'
            sf.write(output_path, reduced_noise, rate)
            
            return output_path
        except Exception as e:
            print(f"Warning: Noise reduction failed: {str(e)}")
            return audio_path

    def normalize_audio(self, audio_path):
        """Normalize audio levels"""
        try:
            audio = AudioSegment.from_wav(audio_path)
            normalized_audio = audio.apply_gain(-20 - audio.dBFS)
            
            output_path = audio_path.rsplit('.', 1)[0] + '_normalized.wav'
            normalized_audio.export(output_path, format="wav")
            
            return output_path
        except Exception as e:
            print(f"Warning: Audio normalization failed: {str(e)}")
            return audio_path

    def process_file(self, file_path, apply_noise_reduction=True, normalize=True, progress_callback=None):
        """Complete preprocessing pipeline"""
        try:
            file_ext = Path(file_path).suffix.lower()
            processed_path = file_path

            if progress_callback:
                progress_callback("📹 Extracting audio from video..." if file_ext in self.supported_video_formats else "🔄 Processing audio...")

            # Extract audio from video if needed
            if file_ext in self.supported_video_formats:
                processed_path = self.extract_audio_from_video(file_path)

            # Only convert to WAV if not already a WAV file or if it's a video file
            if file_ext != '.wav' or file_ext in self.supported_video_formats:
                if progress_callback:
                    progress_callback("🔄 Converting to WAV format...")
                processed_path = self.convert_to_wav(processed_path)

            # Apply noise reduction only if requested and not already applied
            if apply_noise_reduction and '_denoised' not in processed_path:
                if progress_callback:
                    progress_callback("🔇 Applying noise reduction...")
                processed_path = self.reduce_noise(processed_path)

            # Normalize audio only if requested and not already applied
            if normalize and '_normalized' not in processed_path:
                if progress_callback:
                    progress_callback("📊 Normalizing audio levels...")
                processed_path = self.normalize_audio(processed_path)

            if progress_callback:
                progress_callback("✅ Audio preprocessing completed!")
            
            print(f"Final processed audio path: {processed_path}")
            return processed_path

        except Exception as e:
            raise Exception(f"Preprocessing failed: {str(e)}")


# ================================================================
# SECTION 3: SPEAKER DIARIZATION
# ================================================================

class SpeakerDiarization:
    """Handle speaker diarization and identification"""
    
    def __init__(self, progress_callback=None):
        self.progress_callback = progress_callback
        self.diarization_model = None
        self.speaker_embeddings = {}
        
    def log_progress(self, message):
        """Log progress message"""
        if self.progress_callback:
            self.progress_callback(message)
        print(message)
    
    def load_diarization_model(self):
        """Load speaker diarization model"""
        try:
            self.log_progress("🎭 Loading speaker diarization model...")
            
            # Try to import pyannote.audio
            try:
                from pyannote.audio import Pipeline
                from pyannote.audio.pipelines.utils.hook import ProgressHook
                
                # Use a simple clustering-based approach for now
                # In production, you would use a proper diarization model
                self.diarization_model = "clustering"
                self.log_progress("✅ Speaker diarization model loaded!")
                return True
                
            except ImportError:
                self.log_progress("⚠️ pyannote.audio not available, using basic speaker detection")
                self.diarization_model = "basic"
                return True
                
        except Exception as e:
            self.log_progress(f"❌ Failed to load diarization model: {str(e)}")
            return False
    
    def detect_speakers(self, audio_path, segments):
        """Detect and label speakers in audio segments"""
        try:
            self.log_progress("🎤 Detecting speakers...")
            
            if not self.diarization_model:
                self.load_diarization_model()
            
            # Simple speaker detection based on silence gaps and segment characteristics
            speaker_segments = self._basic_speaker_detection(segments)
            
            self.log_progress(f"✅ Detected {len(set([s['speaker'] for s in speaker_segments]))} speakers")
            return speaker_segments
            
        except Exception as e:
            self.log_progress(f"❌ Speaker detection failed: {str(e)}")
            # Return original segments with default speaker labels
            for segment in segments:
                segment['speaker'] = 'Speaker 1'
            return segments
    
    def _basic_speaker_detection(self, segments):
        """Basic speaker detection using silence gaps and segment analysis"""
        if not segments:
            return []
        
        speaker_segments = []
        current_speaker = 1
        last_end_time = 0
        
        for i, segment in enumerate(segments):
            # Check for significant silence gap (potential speaker change)
            silence_gap = segment['start'] - last_end_time
            
            # If silence gap is more than 2 seconds, likely new speaker
            if silence_gap > 2.0 and i > 0:
                current_speaker += 1
            
            # Analyze segment characteristics for speaker change
            if i > 0:
                prev_segment = segments[i-1]
                
                # Check for significant difference in segment length
                length_diff = abs(len(segment['text']) - len(prev_segment['text']))
                if length_diff > 50:  # Significant difference in text length
                    current_speaker += 1
            
            # Create speaker segment
            speaker_segment = segment.copy()
            speaker_segment['speaker'] = f'Speaker {current_speaker}'
            speaker_segments.append(speaker_segment)
            
            last_end_time = segment['end']
        
        return speaker_segments
    
    def get_speaker_statistics(self, speaker_segments):
        """Generate statistics for each speaker"""
        speaker_stats = {}
        
        for segment in speaker_segments:
            speaker = segment['speaker']
            
            if speaker not in speaker_stats:
                speaker_stats[speaker] = {
                    'total_time': 0,
                    'total_words': 0,
                    'segments': 0,
                    'avg_segment_length': 0
                }
            
            # Calculate speaking time
            duration = segment['end'] - segment['start']
            speaker_stats[speaker]['total_time'] += duration
            
            # Count words
            words = len(segment['text'].split())
            speaker_stats[speaker]['total_words'] += words
            
            # Count segments
            speaker_stats[speaker]['segments'] += 1
        
        # Calculate averages
        for speaker in speaker_stats:
            stats = speaker_stats[speaker]
            if stats['segments'] > 0:
                stats['avg_segment_length'] = stats['total_time'] / stats['segments']
        
        return speaker_stats


# ================================================================
# SECTION 4: ANALYTICS ENGINE
# ================================================================

class AnalyticsEngine:
    """Handle transcription analytics and statistics"""
    
    def __init__(self, progress_callback=None):
        self.progress_callback = progress_callback
        
    def log_progress(self, message):
        """Log progress message"""
        if self.progress_callback:
            self.progress_callback(message)
        print(message)
    
    def generate_transcription_analytics(self, result, segments, speaker_segments=None):
        """Generate comprehensive analytics for transcription"""
        try:
            self.log_progress("📊 Generating analytics...")
            
            analytics = {
                'basic_stats': self._calculate_basic_stats(result, segments),
                'language_stats': self._calculate_language_stats(segments),
                'speaker_stats': self._calculate_speaker_stats(speaker_segments) if speaker_segments else None,
                'quality_metrics': self._calculate_quality_metrics(result, segments),
                'processing_metrics': self._calculate_processing_metrics(result)
            }
            
            self.log_progress("✅ Analytics generated successfully!")
            return analytics
            
        except Exception as e:
            self.log_progress(f"❌ Analytics generation failed: {str(e)}")
            return {}
    
    def _calculate_basic_stats(self, result, segments):
        """Calculate basic transcription statistics"""
        total_text = result.get('text', '')
        
        # Calculate duration from segments more reliably
        total_duration = 0
        if segments:
            # Find the maximum end time from all segments
            total_duration = max(segment.get('end', 0) for segment in segments)
        elif result.get('segments'):
            # Fallback to original result segments if processed segments are empty
            total_duration = max(segment.get('end', 0) for segment in result.get('segments', []))
        
        # Count words more accurately
        total_words = len(total_text.split()) if total_text else 0
        
        # Calculate words per minute
        words_per_minute = (total_words / total_duration * 60) if total_duration > 0 else 0
        
        return {
            'total_duration_seconds': total_duration,
            'total_duration_formatted': self._format_duration(total_duration),
            'total_words': total_words,
            'total_characters': len(total_text) if total_text else 0,
            'total_segments': len(segments),
            'words_per_minute': words_per_minute,
            'characters_per_minute': (len(total_text) / total_duration * 60) if total_duration > 0 and total_text else 0
        }
    
    def _calculate_language_stats(self, segments):
        """Calculate language-specific statistics"""
        urdu_segments = 0
        english_segments = 0
        mixed_segments = 0
        
        for segment in segments:
            text = segment.get('text', '')
            urdu_chars = len([c for c in text if c in 'ابپتٹثجچحخدڈذرڑزژسشصضطظعغفقکگللمنںوؤہھیئےآ'])
            english_chars = len([c for c in text if c.isascii() and c.isalpha()])
            
            if urdu_chars > english_chars:
                urdu_segments += 1
            elif english_chars > urdu_chars:
                english_segments += 1
            else:
                mixed_segments += 1
        
        return {
            'urdu_segments': urdu_segments,
            'english_segments': english_segments,
            'mixed_segments': mixed_segments,
            'total_segments': len(segments)
        }
    
    def _calculate_speaker_stats(self, speaker_segments):
        """Calculate speaker-specific statistics"""
        if not speaker_segments:
            return None
        
        speaker_stats = {}
        for segment in speaker_segments:
            speaker = segment.get('speaker', 'Unknown')
            
            if speaker not in speaker_stats:
                speaker_stats[speaker] = {
                    'total_time': 0,
                    'total_words': 0,
                    'segments': 0,
                    'avg_segment_length': 0
                }
            
            duration = segment.get('end', 0) - segment.get('start', 0)
            words = len(segment.get('text', '').split())
            
            speaker_stats[speaker]['total_time'] += duration
            speaker_stats[speaker]['total_words'] += words
            speaker_stats[speaker]['segments'] += 1
        
        # Calculate averages
        for speaker in speaker_stats:
            stats = speaker_stats[speaker]
            if stats['segments'] > 0:
                stats['avg_segment_length'] = stats['total_time'] / stats['segments']
                stats['words_per_minute'] = (stats['total_words'] / stats['total_time'] * 60) if stats['total_time'] > 0 else 0
        
        return speaker_stats
    
    def _calculate_quality_metrics(self, result, segments):
        """Calculate transcription quality metrics"""
        # Calculate confidence scores if available
        confidence_scores = []
        for segment in result.get('segments', []):
            if 'avg_logprob' in segment:
                confidence_scores.append(segment['avg_logprob'])
        
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
        
        # Calculate segment length consistency
        segment_lengths = [seg.get('end', 0) - seg.get('start', 0) for seg in segments]
        length_variance = self._calculate_variance(segment_lengths) if segment_lengths else 0
        
        return {
            'avg_confidence_score': avg_confidence,
            'confidence_percentage': max(0, min(100, (avg_confidence + 1) * 50)),  # Convert to 0-100 scale
            'segment_length_variance': length_variance,
            'consistency_score': max(0, 100 - length_variance * 10)  # Higher variance = lower consistency
        }
    
    def _calculate_processing_metrics(self, result):
        """Calculate processing performance metrics"""
        return {
            'detected_language': result.get('language', 'unknown'),
            'processing_time': result.get('processing_time', 0),
            'model_used': result.get('model_used', 'Whisper medium')
        }
    
    def _format_duration(self, seconds):
        """Format duration in human-readable format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"
    
    def _calculate_variance(self, values):
        """Calculate variance of a list of values"""
        if not values:
            return 0
        
        mean = sum(values) / len(values)
        squared_diff_sum = sum((x - mean) ** 2 for x in values)
        return squared_diff_sum / len(values)


# ================================================================
# SECTION 5: TRANSCRIPTION ENGINE
# ================================================================

class TranscriptionEngine:
    """Handle transcription using Whisper model with enhanced memory management"""

    def __init__(self, model_size="medium", progress_callback=None):
        self.model_size = model_size
        self.model = None
        self.progress_callback = progress_callback
        self.model_cache_dir = os.path.expanduser("~/.cache/whisper")
        self.is_loading = False
        self.load_model()

    def _get_model_path(self):
        """Get the expected model path for caching"""
        model_name = f"{self.model_size}.pt"
        return os.path.join(self.model_cache_dir, model_name)

    def _check_disk_space(self):
        """Check available disk space before loading model"""
        try:
            import shutil
            total, used, free = shutil.disk_usage(self.model_cache_dir)
            free_gb = free / (1024**3)
            
            # Model sizes in GB (approximate)
            model_sizes = {
                "tiny": 0.1,
                "base": 0.2,
                "small": 0.5,
                "medium": 1.5,
                "large": 3.0,
                "large-v2": 3.0,
                "large-v3": 3.0
            }
            
            required_space = model_sizes.get(self.model_size, 2.0)
            
            if self.progress_callback:
                self.progress_callback(f"💾 Checking disk space: {free_gb:.1f}GB available, {required_space}GB needed")
            
            if free_gb < required_space:
                raise Exception(f"Insufficient disk space. Need {required_space}GB, but only {free_gb:.1f}GB available")
            
            return True
        except Exception as e:
            if self.progress_callback:
                self.progress_callback(f"⚠️ Disk space check failed: {str(e)}")
            return False

    def _check_memory_usage(self):
        """Check available memory before loading model"""
        try:
            import psutil
            memory = psutil.virtual_memory()
            available_gb = memory.available / (1024**3)
            
            # Memory requirements for different model sizes
            memory_requirements = {
                "tiny": 1.0,
                "base": 1.5,
                "small": 2.5,
                "medium": 4.0,
                "large": 8.0,
                "large-v2": 8.0,
                "large-v3": 8.0
            }
            
            required_memory = memory_requirements.get(self.model_size, 4.0)
            
            if self.progress_callback:
                self.progress_callback(f"🧠 Memory check: {available_gb:.1f}GB available, {required_memory}GB needed")
            
            if available_gb < required_memory:
                if self.progress_callback:
                    self.progress_callback(f"⚠️ Low memory warning: {available_gb:.1f}GB available, {required_memory}GB recommended")
                return False
            
            return True
        except ImportError:
            if self.progress_callback:
                self.progress_callback("⚠️ psutil not available, skipping memory check")
            return True
        except Exception as e:
            if self.progress_callback:
                self.progress_callback(f"⚠️ Memory check failed: {str(e)}")
            return True

    def _cleanup_old_models(self):
        """Clean up old model files to free space"""
        try:
            if not os.path.exists(self.model_cache_dir):
                return
            
            import time
            current_time = time.time()
            max_age = 30 * 24 * 3600  # 30 days
            
            for filename in os.listdir(self.model_cache_dir):
                if filename.endswith('.pt'):
                    filepath = os.path.join(self.model_cache_dir, filename)
                    file_age = current_time - os.path.getmtime(filepath)
                    
                    if file_age > max_age:
                        try:
                            os.remove(filepath)
                            if self.progress_callback:
                                self.progress_callback(f"🗑️ Cleaned up old model: {filename}")
                        except Exception as e:
                            if self.progress_callback:
                                self.progress_callback(f"⚠️ Failed to clean up {filename}: {str(e)}")
        except Exception as e:
            if self.progress_callback:
                self.progress_callback(f"⚠️ Cleanup failed: {str(e)}")

    def load_model(self):
        """Load Whisper model with enhanced error handling and progress tracking"""
        if self.is_loading:
            if self.progress_callback:
                self.progress_callback("⏳ Model is already loading, please wait...")
            return
        
        self.is_loading = True
        
        try:
            if self.progress_callback:
                self.progress_callback(f"🔍 Checking system resources for {self.model_size} model...")
            
            # Check system resources
            if not self._check_disk_space():
                raise Exception("Insufficient disk space for model loading")
            
            if not self._check_memory_usage():
                if self.progress_callback:
                    self.progress_callback("⚠️ Low memory detected, but continuing...")
            
            # Clean up old models
            self._cleanup_old_models()
            
            # Create cache directory
            os.makedirs(self.model_cache_dir, exist_ok=True)
            
            if self.progress_callback:
                self.progress_callback(f"🤖 Loading Whisper {self.model_size} model...")
                self.progress_callback("📥 This may take several minutes on first run...")
            
            # Set environment variables for better performance
            os.environ['WHISPER_CACHE_DIR'] = self.model_cache_dir
            os.environ['TORCH_HOME'] = self.model_cache_dir
            
            # Load model with timeout protection
            import signal
            import threading
            
            def load_with_timeout():
                try:
                    self.model = whisper.load_model(self.model_size)
                    return True
                except Exception as e:
                    return str(e)
            
            # Use threading to prevent blocking
            result_queue = queue.Queue()
            
            def load_thread():
                try:
                    result = load_with_timeout()
                    result_queue.put(('success', result))
                except Exception as e:
                    result_queue.put(('error', str(e)))
            
            thread = threading.Thread(target=load_thread)
            thread.daemon = True
            thread.start()
            
            # Wait for model loading with progress updates
            timeout = 600  # 10 minutes
            start_time = time.time()
            
            while thread.is_alive():
                elapsed = time.time() - start_time
                if elapsed > timeout:
                    raise Exception(f"Model loading timed out after {timeout} seconds")
                
                if self.progress_callback and elapsed > 30:  # Show progress after 30 seconds
                    self.progress_callback(f"⏳ Still loading model... ({elapsed:.0f}s elapsed)")
                
                time.sleep(1)
            
            # Check result
            if not result_queue.empty():
                status, result = result_queue.get()
                if status == 'error':
                    raise Exception(f"Model loading failed: {result}")
            
            if self.progress_callback:
                self.progress_callback("✅ Model loaded successfully!")
                
        except Exception as e:
            error_msg = f"Failed to load Whisper model: {str(e)}"
            if self.progress_callback:
                self.progress_callback(f"❌ {error_msg}")
            raise Exception(error_msg)
        finally:
            self.is_loading = False

    def transcribe_audio(self, audio_path, language=None, task="transcribe"):
        """Transcribe audio file using Whisper with enhanced error handling"""
        try:
            if self.progress_callback:
                self.progress_callback("🎤 Starting transcription...")

            print(f"Transcribing audio file: {audio_path}")
            print(f"Language: {language}, Task: {task}")

            # Validate audio file before transcription
            self._validate_audio_file(audio_path)

            import time
            start_time = time.time()

            # Load and validate audio with librosa first
            try:
                audio_data, sample_rate = librosa.load(audio_path, sr=16000, mono=True)
                print(f"Audio loaded: {len(audio_data)} samples, {sample_rate} Hz")
                
                # Check if audio is too short
                if len(audio_data) < 1600:  # Less than 0.1 seconds at 16kHz
                    raise Exception("Audio file is too short for transcription (less than 0.1 seconds)")
                
                # Check if audio is mostly silence
                if np.max(np.abs(audio_data)) < 0.01:
                    raise Exception("Audio file appears to be mostly silence")
                    
            except Exception as e:
                print(f"Audio validation failed: {str(e)}")
                raise Exception(f"Audio file validation failed: {str(e)}")

            options = {
                "task": task,
                "fp16": False,
                "verbose": False
            }

            if language:
                options["language"] = language

            # Add error handling for tensor size issues
            try:
                result = self.model.transcribe(audio_path, **options)
            except RuntimeError as e:
                error_msg = str(e).lower()
                if "tensor" in error_msg and "size" in error_msg:
                    print(f"Tensor size error detected: {str(e)}")
                    print("Attempting to fix with alternative approach...")
                    
                    # Try with different options
                    try:
                        print("Retrying with fp16=True...")
                        options["fp16"] = True
                        result = self.model.transcribe(audio_path, **options)
                    except RuntimeError as e2:
                        print(f"Still getting tensor error: {str(e2)}")
                        print("Trying with audio data directly...")
                        
                        # Try loading audio with librosa and passing the array directly
                        try:
                            audio_array, sr = librosa.load(audio_path, sr=16000, mono=True)
                            # Ensure proper shape and type
                            if len(audio_array.shape) > 1:
                                audio_array = np.mean(audio_array, axis=1)
                            
                            # Normalize audio
                            if np.max(np.abs(audio_array)) > 0:
                                audio_array = audio_array / np.max(np.abs(audio_array)) * 0.95
                            
                            print(f"Passing audio array directly: {audio_array.shape}, {audio_array.dtype}")
                            result = self.model.transcribe(audio_array, **options)
                            
                        except Exception as e3:
                            print(f"Direct array approach failed: {str(e3)}")
                            raise Exception(f"All transcription approaches failed. Original error: {str(e)}")
                else:
                    raise e
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            # Add processing information to result
            result['processing_time'] = processing_time
            result['model_used'] = f"Whisper {self.model_size}"
            
            print(f"Whisper result: {result}")
            print(f"Result text: {result.get('text', 'NO TEXT')}")
            print(f"Result segments: {len(result.get('segments', []))}")
            print(f"Detected language: {result.get('language', 'unknown')}")
            print(f"Processing time: {processing_time:.2f} seconds")

            if self.progress_callback:
                self.progress_callback("✅ Transcription completed!")
            
            return result

        except Exception as e:
            print(f"Transcription error: {str(e)}")
            raise Exception(f"Transcription failed: {str(e)}")

    def _validate_audio_file(self, audio_path):
        """Validate audio file before transcription"""
        try:
            # Check if file exists
            if not os.path.exists(audio_path):
                raise Exception(f"Audio file not found: {audio_path}")
            
            # Check file size
            file_size = os.path.getsize(audio_path)
            if file_size == 0:
                raise Exception("Audio file is empty")
            if file_size < 1024:  # Less than 1KB
                raise Exception("Audio file is too small (less than 1KB)")
            
            # Try to load with soundfile to check format
            try:
                with sf.SoundFile(audio_path) as f:
                    duration = len(f) / f.samplerate
                    if duration < 0.1:
                        raise Exception(f"Audio file is too short: {duration:.3f} seconds")
                    print(f"Audio file validation passed: {duration:.2f} seconds, {f.samplerate} Hz, {f.channels} channels")
            except Exception as e:
                print(f"SoundFile validation warning: {str(e)}")
                # Continue with librosa validation
                
        except Exception as e:
            raise Exception(f"Audio file validation failed: {str(e)}")

    def get_segments_with_timestamps(self, result):
        """Extract segments with timestamps"""
        segments = []
        print(f"Processing segments from result: {result}")
        
        for segment in result.get('segments', []):
            # Handle None or missing text
            text = segment.get('text')
            if text is None:
                print(f"Warning: Segment has None text: {segment}")
                continue
            
            # Convert to string and strip
            text = str(text).strip()
            if not text:
                print(f"Warning: Segment has empty text after stripping: {segment}")
                continue
            
            # Improve Urdu text if detected
            if self._is_urdu_text(text):
                text = self._improve_urdu_segment(text)
            
            segments.append({
                'start': segment.get('start', 0),
                'end': segment.get('end', 0),
                'text': text
            })
        
        print(f"Extracted {len(segments)} segments")
        if segments:
            print(f"First segment: {segments[0]}")
        
        return segments
    
    def _is_urdu_text(self, text):
        """Detect if text contains Urdu characters"""
        urdu_chars = set('ابپتٹثجچحخدڈذرڑزژسشصضطظعغفقکگللمنںوؤہھیئےآ')
        text_chars = set(text)
        urdu_ratio = len(text_chars.intersection(urdu_chars)) / len(text_chars) if text_chars else 0
        return urdu_ratio > 0.3  # If more than 30% are Urdu characters
    
    def _improve_urdu_segment(self, text):
        """Improve individual Urdu segment"""
        # Create a temporary quality improver for Urdu text
        quality_improver = TranslationQualityImprover()
        return quality_improver._preprocess_urdu_text(text)


class TranslationQualityImprover:
    """Improve translation quality through post-processing"""
    
    def __init__(self):
        # Parliamentary and political terms
        self.urdu_terms = {
            'وزیر اعظم': 'Prime Minister',
            'صدر': 'President',
            'وزیر': 'Minister',
            'رکن': 'Member',
            'پارلیمنٹ': 'Parliament',
            'اسمبلی': 'Assembly',
            'قانون': 'Law',
            'بل': 'Bill',
            'قرارداد': 'Resolution',
            'بحث': 'Debate',
            'ووٹ': 'Vote',
            'اجلاس': 'Session',
            'کمیٹی': 'Committee',
            'رپورٹ': 'Report',
            'فیصلہ': 'Decision',
            'مشورہ': 'Advice',
            'تجویز': 'Proposal',
            'سوال': 'Question',
            'جواب': 'Answer',
            'عرض': 'Submission',
            'مخالف': 'Opposition',
            'حکومت': 'Government',
            'عوام': 'Public',
            'ملک': 'Country',
            'قوم': 'Nation',
            'جمہوریت': 'Democracy',
            'آئین': 'Constitution',
            'عدالت': 'Court',
            'پولیس': 'Police',
            'فوج': 'Army',
            'تعلیم': 'Education',
            'صحت': 'Health',
            'معیشت': 'Economy',
            'تجارت': 'Trade',
            'صنعت': 'Industry',
            'زراعت': 'Agriculture',
            'توانائی': 'Energy',
            'ماحولیات': 'Environment',
            'ٹیکنالوجی': 'Technology',
            'میڈیا': 'Media',
            'صحافت': 'Journalism'
        }
        
        self.english_terms = {v: k for k, v in self.urdu_terms.items()}
        
        # Urdu text normalization patterns
        self.urdu_normalization = {
            # Common spelling variations
            'آپ': 'آپ',
            'آپکا': 'آپ کا',
            'آپکی': 'آپ کی',
            'آپکے': 'آپ کے',
            'آپکو': 'آپ کو',
            'آپنے': 'آپ نے',
            'آپس': 'آپ سے',
            'آپپر': 'آپ پر',
            'آپکا': 'آپ کا',
            'آپکی': 'آپ کی',
            'آپکے': 'آپ کے',
            'آپکو': 'آپ کو',
            'آپنے': 'آپ نے',
            'آپس': 'آپ سے',
            'آپپر': 'آپ پر',
            
            # Common abbreviations
            'ڈاکٹر': 'ڈاکٹر',
            'پروفیسر': 'پروفیسر',
            'جناب': 'جناب',
            'صاحب': 'صاحب',
            'جناب': 'جناب',
            
            # Common phrases
            'جی ہاں': 'جی ہاں',
            'جی نہیں': 'جی نہیں',
            'شکریہ': 'شکریہ',
            'براہ کرم': 'براہ کرم',
            'معذرت': 'معذرت',
            'خوش آمدید': 'خوش آمدید'
        }
        
        # Urdu grammar improvements
        self.urdu_grammar_fixes = {
            # Remove redundant words
            'ہے ہے': 'ہے',
            'ہیں ہیں': 'ہیں',
            'ہو ہو': 'ہو',
            'ہوگی ہوگی': 'ہوگی',
            'ہوں گے ہوں گے': 'ہوں گے',
            'ہیں گے ہیں گے': 'ہیں گے',
            'کر رہا ہے': 'کر رہا ہے',
            'کر رہی ہے': 'کر رہی ہے',
            'کر رہے ہیں': 'کر رہے ہیں',
            
            # Fix common grammar issues
            'میں نے کہا': 'میں نے کہا',
            'آپ نے کہا': 'آپ نے کہا',
            'وہ نے کہا': 'وہ نے کہا',
            'ہم نے کہا': 'ہم نے کہا',
            'آپ نے کہا': 'آپ نے کہا'
        }
    
    def improve_translation(self, text, source_lang, target_lang):
        """Improve translation quality through various techniques"""
        if not text or not text.strip():
            return text
        
        improved_text = text
        
        # 1. Preprocess Urdu text if source is Urdu
        if source_lang == 'ur':
            improved_text = self._preprocess_urdu_text(improved_text)
        
        # 2. Fix common translation errors
        improved_text = self._fix_common_errors(improved_text, source_lang, target_lang)
        
        # 3. Apply terminology consistency
        improved_text = self._apply_terminology_consistency(improved_text, source_lang, target_lang)
        
        # 4. Improve sentence structure
        improved_text = self._improve_sentence_structure(improved_text, target_lang)
        
        # 5. Fix punctuation and formatting
        improved_text = self._fix_punctuation(improved_text, target_lang)
        
        # 6. Post-process Urdu text if target is Urdu
        if target_lang == 'ur':
            improved_text = self._postprocess_urdu_text(improved_text)
        
        return improved_text
    
    def _fix_common_errors(self, text, source_lang, target_lang):
        """Fix common translation errors"""
        if target_lang == 'en':
            # Fix common English translation issues
            fixes = {
                'is the world': 'is the world',
                'is a lot': 'is a lot',
                'is very': 'is very',
                'is much': 'is much',
                'is many': 'are many',
                'is some': 'are some',
                'is few': 'are few',
                'is several': 'are several',
                'is all': 'are all',
                'is both': 'are both',
                'is each': 'is each',
                'is every': 'is every',
                'is any': 'is any',
                'is no': 'is no',
                'is none': 'is none',
                'is nothing': 'is nothing',
                'is everything': 'is everything',
                'is something': 'is something',
                'is anything': 'is anything',
                'is someone': 'is someone',
                'is anyone': 'is anyone',
                'is everyone': 'is everyone',
                'is nobody': 'is nobody',
                'is everybody': 'is everybody',
                'is somebody': 'is somebody',
                'is anybody': 'is anybody'
            }
            
            for wrong, correct in fixes.items():
                text = text.replace(wrong, correct)
        
        elif target_lang == 'ur':
            # Fix common Urdu translation issues
            fixes = {
                'ہے ہے': 'ہے',
                'ہیں ہیں': 'ہیں',
                'ہو ہو': 'ہو',
                'ہوگی ہوگی': 'ہوگی',
                'ہوں گے ہوں گے': 'ہوں گے',
                'ہیں گے ہیں گے': 'ہیں گے'
            }
            
            for wrong, correct in fixes.items():
                text = text.replace(wrong, correct)
        
        return text
    
    def _apply_terminology_consistency(self, text, source_lang, target_lang):
        """Apply consistent terminology for parliamentary terms"""
        if target_lang == 'en':
            # Replace Urdu terms with consistent English translations
            for urdu_term, english_term in self.urdu_terms.items():
                text = text.replace(urdu_term, english_term)
        elif target_lang == 'ur':
            # Replace English terms with consistent Urdu translations
            for english_term, urdu_term in self.english_terms.items():
                text = text.replace(english_term, urdu_term)
        
        return text
    
    def _improve_sentence_structure(self, text, target_lang):
        """Improve sentence structure and fluency"""
        if target_lang == 'en':
            # Fix common English sentence structure issues
            text = text.replace('  ', ' ')  # Remove double spaces
            text = text.replace(' .', '.')  # Fix spacing before periods
            text = text.replace(' ,', ',')  # Fix spacing before commas
            text = text.replace(' !', '!')  # Fix spacing before exclamation
            text = text.replace(' ?', '?')  # Fix spacing before question mark
            
            # Capitalize first letter of sentences
            sentences = text.split('. ')
            improved_sentences = []
            for sentence in sentences:
                if sentence and sentence[0].islower():
                    sentence = sentence[0].upper() + sentence[1:]
                improved_sentences.append(sentence)
            text = '. '.join(improved_sentences)
        
        elif target_lang == 'ur':
            # Fix common Urdu sentence structure issues
            text = text.replace('  ', ' ')  # Remove double spaces
            text = text.replace(' .', '.')  # Fix spacing before periods
            text = text.replace(' ،', '،')  # Fix spacing before Urdu comma
            text = text.replace(' !', '!')  # Fix spacing before exclamation
            text = text.replace(' ?', '?')  # Fix spacing before question mark
        
        return text
    
    def _preprocess_urdu_text(self, text):
        """Preprocess Urdu text before translation"""
        if not text:
            return text
        
        # 1. Normalize Urdu text
        text = self._normalize_urdu_text(text)
        
        # 2. Fix common Urdu spelling issues
        text = self._fix_urdu_spelling(text)
        
        # 3. Remove redundant words
        text = self._remove_redundant_urdu_words(text)
        
        # 4. Fix Urdu grammar issues
        text = self._fix_urdu_grammar(text)
        
        return text
    
    def _postprocess_urdu_text(self, text):
        """Post-process Urdu text after translation"""
        if not text:
            return text
        
        # 1. Apply Urdu-specific formatting
        text = self._format_urdu_text(text)
        
        # 2. Fix Urdu punctuation
        text = self._fix_urdu_punctuation(text)
        
        # 3. Ensure proper Urdu sentence structure
        text = self._improve_urdu_sentence_structure(text)
        
        return text
    
    def _normalize_urdu_text(self, text):
        """Normalize Urdu text for better processing"""
        # Apply normalization patterns
        for pattern, replacement in self.urdu_normalization.items():
            text = text.replace(pattern, replacement)
        
        # Fix common spacing issues
        text = text.replace('  ', ' ')  # Remove double spaces
        text = text.replace('۔۔', '۔')  # Remove double periods
        text = text.replace('،،', '،')  # Remove double commas
        
        return text
    
    def _fix_urdu_spelling(self, text):
        """Fix common Urdu spelling issues"""
        # Common spelling corrections
        spelling_fixes = {
            'آپکا': 'آپ کا',
            'آپکی': 'آپ کی',
            'آپکے': 'آپ کے',
            'آپکو': 'آپ کو',
            'آپنے': 'آپ نے',
            'آپس': 'آپ سے',
            'آپپر': 'آپ پر',
            'میرا': 'میرا',
            'میری': 'میری',
            'میرے': 'میرے',
            'مجھے': 'مجھے',
            'مجھ': 'مجھ',
            'ہمارا': 'ہمارا',
            'ہماری': 'ہماری',
            'ہمارے': 'ہمارے',
            'ہمیں': 'ہمیں',
            'ہم': 'ہم'
        }
        
        for wrong, correct in spelling_fixes.items():
            text = text.replace(wrong, correct)
        
        return text
    
    def _remove_redundant_urdu_words(self, text):
        """Remove redundant words in Urdu text"""
        # Remove redundant words
        for redundant, replacement in self.urdu_grammar_fixes.items():
            text = text.replace(redundant, replacement)
        
        return text
    
    def _fix_urdu_grammar(self, text):
        """Fix common Urdu grammar issues"""
        # Fix verb agreement
        grammar_fixes = {
            'میں کر رہا ہوں': 'میں کر رہا ہوں',
            'میں کر رہی ہوں': 'میں کر رہی ہوں',
            'آپ کر رہے ہیں': 'آپ کر رہے ہیں',
            'وہ کر رہا ہے': 'وہ کر رہا ہے',
            'وہ کر رہی ہے': 'وہ کر رہی ہے',
            'وہ کر رہے ہیں': 'وہ کر رہے ہیں'
        }
        
        for wrong, correct in grammar_fixes.items():
            text = text.replace(wrong, correct)
        
        return text
    
    def _format_urdu_text(self, text):
        """Format Urdu text properly"""
        # Ensure proper spacing around Urdu punctuation
        text = text.replace('۔', '۔ ')
        text = text.replace('،', '، ')
        text = text.replace('!', '! ')
        text = text.replace('?', '? ')
        
        # Remove extra spaces
        text = ' '.join(text.split())
        
        return text
    
    def _fix_urdu_punctuation(self, text):
        """Fix Urdu punctuation"""
        # Fix common punctuation issues
        text = text.replace('۔۔', '۔')  # Remove double periods
        text = text.replace('،،', '،')  # Remove double commas
        text = text.replace('!!', '!')   # Remove double exclamation
        text = text.replace('??', '?')   # Remove double question
        
        # Ensure proper sentence endings
        if text and not text.endswith(('.', '!', '?', '۔')):
            text += '۔'
        
        return text
    
    def _improve_urdu_sentence_structure(self, text):
        """Improve Urdu sentence structure"""
        # Fix common sentence structure issues
        structure_fixes = {
            'میں نے کہا ہے': 'میں نے کہا ہے',
            'آپ نے کہا ہے': 'آپ نے کہا ہے',
            'وہ نے کہا ہے': 'وہ نے کہا ہے',
            'ہم نے کہا ہے': 'ہم نے کہا ہے',
            'آپ نے کہا ہے': 'آپ نے کہا ہے'
        }
        
        for wrong, correct in structure_fixes.items():
            text = text.replace(wrong, correct)
        
        return text
    
    def _fix_punctuation(self, text, target_lang):
        """Fix punctuation and formatting issues"""
        if target_lang == 'en':
            # Fix English punctuation
            text = text.strip()
            if text and not text.endswith(('.', '!', '?')):
                text += '.'
        
        elif target_lang == 'ur':
            # Fix Urdu punctuation
            text = text.strip()
            if text and not text.endswith(('.', '!', '?', '۔')):
                text += '۔'
        
        return text


class TranslationEngine:
    """Handle text translation between Urdu and English with enhanced quality"""

    def __init__(self, progress_callback=None):
        self.translator = None
        self.progress_callback = progress_callback
        self.quality_improver = TranslationQualityImprover()
        self.load_translator()

    def load_translator(self):
        """Load Google Translate translator"""
        try:
            if self.progress_callback:
                self.progress_callback("🌐 Loading translation engine...")
            
            from googletrans import Translator
            self.translator = Translator()
            
            # Test the translator with a simple translation
            test_result = self.translator.translate("Hello", dest="es")
            print(f"Translation engine test: 'Hello' -> '{test_result.text}'")
            
            if self.progress_callback:
                self.progress_callback("✅ Translation engine loaded!")
        except Exception as e:
            print(f"Translation engine load error: {str(e)}")
            traceback.print_exc()
            raise Exception(f"Failed to load translation engine: {str(e)}")

    def detect_language(self, text):
        """Detect the language of the text"""
        try:
            if not self.translator:
                return "unknown"
            
            result = self.translator.detect(text)
            return result.lang
        except Exception as e:
            print(f"Language detection failed: {str(e)}")
            return "unknown"

    def translate_text(self, text, target_language="en", source_language=None):
        """Translate text to target language with quality improvement"""
        try:
            if not self.translator:
                raise Exception("Translation engine not loaded")
            
            # Validate input text
            if text is None:
                raise Exception("Text to translate is None")
            
            if not isinstance(text, str):
                text = str(text)
            
            text = text.strip()
            if not text:
                raise Exception("Text to translate is empty")
            
            print(f"Translating text: '{text[:50]}...' to {target_language}")
            
            if self.progress_callback:
                self.progress_callback(f"🔄 Translating to {target_language}...")
            
            # Try translation with retry logic
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    # Handle source language - don't pass None to googletrans
                    translate_kwargs = {
                        'text': text,
                        'dest': target_language
                    }
                    
                    # Only add src if it's not None
                    if source_language is not None:
                        translate_kwargs['src'] = source_language
                    
                    # Translate the text
                    result = self.translator.translate(**translate_kwargs)
                    
                    # Improve translation quality
                    improved_text = self.quality_improver.improve_translation(
                        result.text, 
                        result.src, 
                        target_language
                    )
                    
                    print(f"Original translation: {result.text[:50]}...")
                    print(f"Improved translation: {improved_text[:50]}...")
                    
                    if self.progress_callback:
                        self.progress_callback("✅ Translation completed and improved!")
                    
                    return {
                        'translated_text': improved_text,
                        'original_translation': result.text,
                        'source_language': result.src,
                        'target_language': result.dest,
                        'confidence': getattr(result, 'confidence', None),
                        'improved': improved_text != result.text
                    }
                    
                except Exception as e:
                    print(f"Translation attempt {attempt + 1} failed: {str(e)}")
                    if attempt == max_retries - 1:
                        raise e
                    import time
                    time.sleep(1)  # Wait before retry
            
        except Exception as e:
            print(f"Translation error: {str(e)}")
            print(f"Text type: {type(text)}")
            print(f"Text value: {repr(text)}")
            traceback.print_exc()
            raise Exception(f"Translation failed: {str(e)}")

    def translate_segments(self, segments, target_language="en", source_language=None):
        """Translate segments with timestamps"""
        try:
            if self.progress_callback:
                self.progress_callback("🔄 Translating segments...")
            
            # Validate segments
            if not segments:
                raise Exception("No segments provided for translation")
            
            if not isinstance(segments, list):
                raise Exception("Segments must be a list")
            
            # Clean and validate segments first
            cleaned_segments = self._clean_segments(segments)
            print(f"Original segments: {len(segments)}, Cleaned segments: {len(cleaned_segments)}")
            
            translated_segments = []
            total_segments = len(cleaned_segments)
            
            for i, segment in enumerate(cleaned_segments):
                if self.progress_callback:
                    progress = (i / total_segments) * 100
                    self.progress_callback(f"Translating segments... {progress:.0f}%")
                
                # Translate the text
                translation_result = self.translate_text(
                    segment['text'], 
                    target_language, 
                    source_language
                )
                
                translated_segments.append({
                    'start': segment.get('start', 0),
                    'end': segment.get('end', 0),
                    'original_text': segment['text'],
                    'translated_text': translation_result['translated_text'],
                    'original_translation': translation_result.get('original_translation', ''),
                    'source_language': translation_result['source_language'],
                    'target_language': translation_result['target_language'],
                    'improved': translation_result.get('improved', False)
                })
            
            if self.progress_callback:
                self.progress_callback("✅ All segments translated!")
            
            return translated_segments
            
        except Exception as e:
            raise Exception(f"Segment translation failed: {str(e)}")

    def _clean_segments(self, segments):
        """Clean and validate segments, removing invalid ones"""
        cleaned = []
        
        for i, segment in enumerate(segments):
            try:
                # Validate segment structure
                if not isinstance(segment, dict):
                    print(f"Warning: Segment {i} is not a dictionary, skipping")
                    continue
                
                if 'text' not in segment:
                    print(f"Warning: Segment {i} missing 'text' field, skipping")
                    continue
                
                # Handle None text
                if segment['text'] is None:
                    print(f"Warning: Segment {i} has None text, skipping")
                    continue
                
                # Convert to string if needed
                if not isinstance(segment['text'], str):
                    segment['text'] = str(segment['text'])
                
                # Skip empty segments
                if not segment['text'].strip():
                    print(f"Warning: Segment {i} has empty text, skipping")
                    continue
                
                # Preprocess Urdu text if detected
                if self._is_urdu_text(segment['text']):
                    quality_improver = TranslationQualityImprover()
                    segment['text'] = quality_improver._preprocess_urdu_text(segment['text'])
                
                # Add to cleaned segments
                cleaned.append(segment)
                
            except Exception as e:
                print(f"Warning: Error processing segment {i}: {e}")
                continue
        
        return cleaned
    
    def _is_urdu_text(self, text):
        """Detect if text contains Urdu characters"""
        urdu_chars = set('ابپتٹثجچحخدڈذرڑزژسشصضطظعغفقکگللمنںوؤہھیئےآ')
        text_chars = set(text)
        urdu_ratio = len(text_chars.intersection(urdu_chars)) / len(text_chars) if text_chars else 0
        return urdu_ratio > 0.3  # If more than 30% are Urdu characters

    def translate_urdu_to_english(self, text):
        """Convenience method to translate Urdu to English"""
        return self.translate_text(text, target_language="en", source_language="ur")

    def translate_english_to_urdu(self, text):
        """Convenience method to translate English to Urdu"""
        return self.translate_text(text, target_language="ur", source_language="en")
    
    def improve_urdu_transcription(self, text):
        """Improve Urdu transcription quality"""
        if not text or not self._is_urdu_text(text):
            return text
        
        # Apply Urdu-specific improvements using quality improver
        quality_improver = TranslationQualityImprover()
        improved_text = quality_improver._preprocess_urdu_text(text)
        improved_text = quality_improver._postprocess_urdu_text(improved_text)
        
        return improved_text


class OutputFormatter:
    """Handle different output formats"""

    def format_plain_text(self, result, segments=None):
        """Format as plain text"""
        if segments:
            text = " ".join([seg['text'] for seg in segments])
        else:
            text = result.get('text', '')
        return text.strip()

    def format_timestamped_text(self, segments):
        """Format text with timestamps"""
        formatted_text = []
        for seg in segments:
            start_time = self._seconds_to_time(seg['start'])
            end_time = self._seconds_to_time(seg['end'])
            formatted_text.append(f"[{start_time} - {end_time}] {seg['text']}")
        return "\n".join(formatted_text)

    def format_srt_subtitle(self, segments):
        """Format as SRT subtitle file"""
        srt_content = []
        for i, seg in enumerate(segments, 1):
            start_time = self._seconds_to_srt_time(seg['start'])
            end_time = self._seconds_to_srt_time(seg['end'])
            
            srt_content.append(f"{i}")
            srt_content.append(f"{start_time} --> {end_time}")
            srt_content.append(seg['text'])
            srt_content.append("")
        
        return "\n".join(srt_content)

    def format_translated_text(self, translated_segments):
        """Format translated segments as plain text"""
        return " ".join([seg['translated_text'] for seg in translated_segments])

    def format_timestamped_translated_text(self, translated_segments):
        """Format translated text with timestamps"""
        formatted_text = []
        for seg in translated_segments:
            start_time = self._seconds_to_time(seg['start'])
            end_time = self._seconds_to_time(seg['end'])
            formatted_text.append(f"[{start_time} - {end_time}] {seg['translated_text']}")
        return "\n".join(formatted_text)

    def format_bilingual_text(self, original_segments, translated_segments):
        """Format bilingual text (original + translation)"""
        formatted_text = []
        for i, (orig, trans) in enumerate(zip(original_segments, translated_segments)):
            start_time = self._seconds_to_time(orig['start'])
            end_time = self._seconds_to_time(orig['end'])
            formatted_text.append(f"[{start_time} - {end_time}]")
            formatted_text.append(f"Original: {orig['text']}")
            formatted_text.append(f"Translation: {trans['translated_text']}")
            formatted_text.append("")
        return "\n".join(formatted_text)

    def format_bilingual_srt(self, original_segments, translated_segments):
        """Format bilingual SRT subtitles"""
        srt_content = []
        for i, (orig, trans) in enumerate(zip(original_segments, translated_segments), 1):
            start_time = self._seconds_to_srt_time(orig['start'])
            end_time = self._seconds_to_srt_time(orig['end'])
            
            srt_content.append(f"{i}")
            srt_content.append(f"{start_time} --> {end_time}")
            srt_content.append(f"{orig['text']}")
            srt_content.append(f"{trans['translated_text']}")
            srt_content.append("")
        
        return "\n".join(srt_content)

    def _seconds_to_time(self, seconds):
        """Convert seconds to HH:MM:SS format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def _seconds_to_srt_time(self, seconds):
        """Convert seconds to SRT time format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    # ================================================================
    # ADVANCED EXPORT FORMATS (Phase 1 Enhancement)
    # ================================================================

    def format_json(self, result, segments, speaker_segments=None, analytics=None):
        """Format as JSON with comprehensive metadata"""
        import json
        
        json_data = {
            'metadata': {
                'file_info': {
                    'detected_language': result.get('language', 'unknown'),
                    'total_duration': result.get('segments', [{}])[-1].get('end', 0) if result.get('segments') else 0,
                    'total_segments': len(segments),
                    'processing_timestamp': datetime.datetime.now().isoformat()
                },
                'transcription_info': {
                    'model_used': getattr(result, 'model_used', 'whisper'),
                    'confidence_score': getattr(result, 'confidence', 0),
                    'language_detection_confidence': getattr(result, 'language_probability', 0)
                }
            },
            'segments': segments,
            'full_text': result.get('text', ''),
            'analytics': analytics or {}
        }
        
        if speaker_segments:
            json_data['speaker_segments'] = speaker_segments
            json_data['speaker_analysis'] = self._generate_speaker_analysis(speaker_segments)
        
        return json.dumps(json_data, indent=2, ensure_ascii=False)

    def format_xml(self, result, segments, speaker_segments=None):
        """Format as XML with structured data"""
        xml_content = ['<?xml version="1.0" encoding="UTF-8"?>']
        xml_content.append('<transcription>')
        
        # Metadata
        xml_content.append('  <metadata>')
        xml_content.append(f'    <language>{result.get("language", "unknown")}</language>')
        xml_content.append(f'    <total_duration>{result.get("segments", [{}])[-1].get("end", 0) if result.get("segments") else 0}</total_duration>')
        xml_content.append(f'    <total_segments>{len(segments)}</total_segments>')
        xml_content.append(f'    <timestamp>{datetime.datetime.now().isoformat()}</timestamp>')
        xml_content.append('  </metadata>')
        
        # Full text
        xml_content.append('  <full_text>')
        xml_content.append(f'    {result.get("text", "")}')
        xml_content.append('  </full_text>')
        
        # Segments
        xml_content.append('  <segments>')
        for i, segment in enumerate(segments):
            xml_content.append(f'    <segment id="{i+1}">')
            xml_content.append(f'      <start>{segment["start"]}</start>')
            xml_content.append(f'      <end>{segment["end"]}</end>')
            xml_content.append(f'      <text>{segment["text"]}</text>')
            if speaker_segments and i < len(speaker_segments):
                xml_content.append(f'      <speaker>{speaker_segments[i]["speaker"]}</speaker>')
            xml_content.append('    </segment>')
        xml_content.append('  </segments>')
        
        xml_content.append('</transcription>')
        return '\n'.join(xml_content)

    def format_vtt(self, segments, speaker_segments=None):
        """Format as WebVTT subtitle file"""
        vtt_content = ['WEBVTT', '']
        
        for i, segment in enumerate(segments):
            start_time = self._seconds_to_vtt_time(segment['start'])
            end_time = self._seconds_to_vtt_time(segment['end'])
            
            # Add speaker label if available
            text = segment['text']
            if speaker_segments and i < len(speaker_segments):
                speaker = speaker_segments[i]['speaker']
                text = f"<v {speaker}>{text}"
            
            vtt_content.append(f"{start_time} --> {end_time}")
            vtt_content.append(text)
            vtt_content.append("")
        
        return '\n'.join(vtt_content)

    def format_ebu_stl(self, segments, speaker_segments=None):
        """Format as EBU-STL subtitle file (professional broadcast standard)"""
        # EBU-STL header
        stl_content = []
        stl_content.append("0001")  # TTI block number
        stl_content.append("00")    # Subtitle group number
        stl_content.append("00")    # Subtitle number
        stl_content.append("00")    # Extension block number
        stl_content.append("00")    # Cumulative status
        stl_content.append("0000")  # Time code in
        stl_content.append("0000")  # Time code out
        stl_content.append("00")    # Vertical position
        stl_content.append("00")    # Justification code
        stl_content.append("00")    # Comment flag
        stl_content.append("")      # Text field (112 characters)
        stl_content.append("")      # Extension field
        
        # Add segments
        for i, segment in enumerate(segments):
            start_time = self._seconds_to_ebu_time(segment['start'])
            end_time = self._seconds_to_ebu_time(segment['end'])
            text = segment['text'][:112]  # EBU-STL text limit
            
            stl_content.append(f"{i+1:04d}")  # TTI block number
            stl_content.append("00")          # Subtitle group number
            stl_content.append(f"{i+1:02d}")  # Subtitle number
            stl_content.append("00")          # Extension block number
            stl_content.append("00")          # Cumulative status
            stl_content.append(start_time)    # Time code in
            stl_content.append(end_time)      # Time code out
            stl_content.append("00")          # Vertical position
            stl_content.append("01")          # Justification code (centered)
            stl_content.append("00")          # Comment flag
            stl_content.append(text.ljust(112))  # Text field
            stl_content.append("")            # Extension field
        
        return '\n'.join(stl_content)

    def format_csv(self, segments, speaker_segments=None):
        """Format as CSV with timestamp and text data"""
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        headers = ['Start Time', 'End Time', 'Duration', 'Text', 'Words']
        if speaker_segments:
            headers.append('Speaker')
        writer.writerow(headers)
        
        # Data rows
        for i, segment in enumerate(segments):
            start_time = self._seconds_to_time(segment['start'])
            end_time = self._seconds_to_time(segment['end'])
            duration = segment['end'] - segment['start']
            text = segment['text']
            words = len(text.split())
            
            row = [start_time, end_time, f"{duration:.2f}", text, words]
            if speaker_segments and i < len(speaker_segments):
                row.append(speaker_segments[i]['speaker'])
            
            writer.writerow(row)
        
        return output.getvalue()

    def format_markdown(self, result, segments, speaker_segments=None, analytics=None):
        """Format as Markdown with structured content"""
        md_content = []
        
        # Header
        md_content.append("# Transcription Report")
        md_content.append("")
        md_content.append(f"**File:** {getattr(result, 'file_name', 'Unknown')}")
        md_content.append(f"**Language:** {result.get('language', 'Unknown')}")
        md_content.append(f"**Duration:** {self._format_duration(result.get('segments', [{}])[-1].get('end', 0) if result.get('segments') else 0)}")
        md_content.append(f"**Total Segments:** {len(segments)}")
        md_content.append("")
        
        # Analytics section
        if analytics:
            md_content.append("## Analytics")
            md_content.append("")
            
            if 'basic_stats' in analytics:
                stats = analytics['basic_stats']
                md_content.append(f"- **Total Words:** {stats.get('total_words', 0)}")
                md_content.append(f"- **Words per Minute:** {stats.get('words_per_minute', 0):.1f}")
                md_content.append(f"- **Characters per Minute:** {stats.get('characters_per_minute', 0):.1f}")
                md_content.append("")
        
        # Full text
        md_content.append("## Full Transcription")
        md_content.append("")
        md_content.append(result.get('text', ''))
        md_content.append("")
        
        # Segmented text
        md_content.append("## Segmented Transcription")
        md_content.append("")
        
        for i, segment in enumerate(segments):
            start_time = self._seconds_to_time(segment['start'])
            end_time = self._seconds_to_time(segment['end'])
            
            md_content.append(f"### Segment {i+1} ({start_time} - {end_time})")
            if speaker_segments and i < len(speaker_segments):
                md_content.append(f"**Speaker:** {speaker_segments[i]['speaker']}")
            md_content.append("")
            md_content.append(segment['text'])
            md_content.append("")
        
        return '\n'.join(md_content)

    def _generate_speaker_analysis(self, speaker_segments):
        """Generate speaker analysis for JSON export"""
        speaker_stats = {}
        
        for segment in speaker_segments:
            speaker = segment['speaker']
            if speaker not in speaker_stats:
                speaker_stats[speaker] = {
                    'total_time': 0,
                    'total_words': 0,
                    'segments': 0
                }
            
            duration = segment['end'] - segment['start']
            words = len(segment['text'].split())
            
            speaker_stats[speaker]['total_time'] += duration
            speaker_stats[speaker]['total_words'] += words
            speaker_stats[speaker]['segments'] += 1
        
        return speaker_stats

    def _seconds_to_vtt_time(self, seconds):
        """Convert seconds to WebVTT time format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"

    def _seconds_to_ebu_time(self, seconds):
        """Convert seconds to EBU-STL time format (HHMMSSFF)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        frames = int((seconds % 1) * 25)  # 25 fps for EBU-STL
        return f"{hours:02d}{minutes:02d}{secs:02d}{frames:02d}"

    def _format_duration(self, seconds):
        """Format duration in human-readable format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours}h {minutes}m {secs}s"
        else:
            return f"{minutes}m {secs}s"


class TranscriptionSystem:
    """Main transcription system"""

    def __init__(self, model_size="medium", progress_callback=None):
        self.preprocessor = AudioPreprocessor()
        self.transcription_engine = TranscriptionEngine(model_size, progress_callback)
        self.translation_engine = TranslationEngine(progress_callback)
        self.speaker_diarization = SpeakerDiarization(progress_callback)
        self.analytics_engine = AnalyticsEngine(progress_callback)
        self.formatter = OutputFormatter()
        self.temp_files = []
        self.progress_callback = progress_callback

    def transcribe_file(self, file_path, language=None, noise_reduction=True, 
                       normalize_audio=True, enable_speaker_diarization=True):
        """Main transcription function with Phase 1 enhancements"""
        try:
            # Step 1: Preprocess audio
            if self.progress_callback:
                self.progress_callback("🔧 Preprocessing audio...")
            
            processed_audio = self.preprocessor.process_file(
                file_path,
                apply_noise_reduction=noise_reduction,
                normalize=normalize_audio,
                progress_callback=self.progress_callback
            )
            self.temp_files.append(processed_audio)

            # Step 2: Transcribe with fallback mechanism
            if self.progress_callback:
                self.progress_callback("🎤 Transcribing audio...")
            
            # Try transcription with fallback to smaller models if needed
            result, segments = self._transcribe_with_fallback(processed_audio, language)

            # Step 3: Speaker Diarization (Phase 1 Enhancement)
            speaker_segments = None
            if enable_speaker_diarization and segments:
                if self.progress_callback:
                    self.progress_callback("🎭 Detecting speakers...")
                speaker_segments = self.speaker_diarization.detect_speakers(processed_audio, segments)

            # Step 4: Generate Analytics (Phase 1 Enhancement)
            analytics = None
            if self.progress_callback:
                self.progress_callback("📊 Generating analytics...")
            analytics = self.analytics_engine.generate_transcription_analytics(result, segments, speaker_segments)

            # Step 5: Format output with enhanced formats
            if self.progress_callback:
                self.progress_callback("📝 Formatting results...")
            
            outputs = self._format_outputs(result, segments, speaker_segments, analytics)

            # Step 6: Generate metadata
            metadata = self._generate_metadata(file_path, result, analytics)

            return {
                'success': True,
                'transcription': outputs,
                'metadata': metadata,
                'raw_result': result,
                'segments': segments,
                'speaker_segments': speaker_segments,
                'analytics': analytics
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'transcription': None,
                'metadata': None,
                'speaker_segments': None,
                'analytics': None
            }
        finally:
            self._cleanup_temp_files()

    def _transcribe_with_fallback(self, audio_path, language):
        """Transcribe with fallback to smaller models if needed"""
        model_sizes = ["medium", "base", "small", "tiny"]
        current_model_size = self.transcription_engine.model_size
        
        # Start with the current model size
        if current_model_size in model_sizes:
            model_sizes.remove(current_model_size)
            model_sizes.insert(0, current_model_size)
        
        for model_size in model_sizes:
            try:
                if self.progress_callback:
                    self.progress_callback(f"🎤 Trying {model_size} model...")
                
                # Create new transcription engine with current model size
                if model_size != self.transcription_engine.model_size:
                    print(f"Switching to {model_size} model due to previous failure")
                    self.transcription_engine = TranscriptionEngine(model_size, self.progress_callback)
                
                result = self.transcription_engine.transcribe_audio(audio_path, language)
                segments = self.transcription_engine.get_segments_with_timestamps(result)
                
                if self.progress_callback:
                    self.progress_callback(f"✅ Successfully transcribed with {model_size} model!")
                
                return result, segments
                
            except Exception as e:
                error_msg = str(e).lower()
                if "tensor" in error_msg and "size" in error_msg:
                    print(f"Tensor size error with {model_size} model: {str(e)}")
                    if model_size == model_sizes[-1]:  # Last model to try
                        raise Exception(f"All model sizes failed with tensor errors. Last error: {str(e)}")
                    continue
                else:
                    # Non-tensor error, don't retry
                    raise e
        
        # This should never be reached, but just in case
        raise Exception("Failed to transcribe with any available model")

    def _format_outputs(self, result, segments, speaker_segments=None, analytics=None):
        """Format outputs in different formats with Phase 1 enhancements"""
        outputs = {}
        
        print(f"Formatting outputs - Segments: {len(segments) if segments else 0}")
        if segments:
            print(f"First segment text: {segments[0]['text'] if segments else 'No segments'}")
        
        # Basic formats (existing functionality preserved)
        outputs['plain_text'] = self.formatter.format_plain_text(result, segments)
        outputs['timestamped_text'] = self.formatter.format_timestamped_text(segments)
        outputs['srt_subtitles'] = self.formatter.format_srt_subtitle(segments)
        
        # Advanced export formats (Phase 1 Enhancement)
        outputs['json'] = self.formatter.format_json(result, segments, speaker_segments, analytics)
        outputs['xml'] = self.formatter.format_xml(result, segments, speaker_segments)
        outputs['vtt'] = self.formatter.format_vtt(segments, speaker_segments)
        outputs['csv'] = self.formatter.format_csv(segments, speaker_segments)
        outputs['markdown'] = self.formatter.format_markdown(result, segments, speaker_segments, analytics)
        
        # Professional broadcast format
        outputs['ebu_stl'] = self.formatter.format_ebu_stl(segments, speaker_segments)
        
        # Speaker-specific formats (if speaker diarization is enabled)
        if speaker_segments:
            outputs['speaker_annotated_text'] = self._format_speaker_annotated_text(speaker_segments)
            outputs['speaker_annotated_srt'] = self._format_speaker_annotated_srt(speaker_segments)
        
        print(f"Formatted plain_text: {outputs['plain_text'][:100]}...")
        
        return outputs

    def _generate_metadata(self, file_path, result, analytics=None):
        """Generate transcription metadata with Phase 1 enhancements"""
        # Calculate duration and word count from analytics if available
        duration_seconds = 0
        total_words = 0
        
        if analytics and 'basic_stats' in analytics:
            basic_stats = analytics['basic_stats']
            duration_seconds = basic_stats.get('total_duration_seconds', 0)
            total_words = basic_stats.get('total_words', 0)
        else:
            # Fallback: calculate from segments
            segments = result.get('segments', [])
            if segments:
                duration_seconds = max(segment.get('end', 0) for segment in segments)
                total_words = len(result.get('text', '').split())
        
        metadata = {
            'filename': os.path.basename(file_path),
            'transcription_date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'detected_language': result.get('language', 'Unknown'),
            'duration': f"{duration_seconds:.2f} seconds",
            'total_words': total_words,
            'model_used': result.get('model_used', f"Whisper {self.transcription_engine.model_size}"),
            'processing_time': f"{result.get('processing_time', 0):.2f} seconds",
            'system': "National Assembly Transcription System v2.1 (Phase 1 Enhanced)"
        }
        
        # Add analytics data if available
        if analytics:
            metadata['analytics'] = analytics
        
        return metadata

    def _format_speaker_annotated_text(self, speaker_segments):
        """Group all text by each speaker into a single paragraph, no timestamps, no repeated labels."""
        if not speaker_segments:
            return ""
        from collections import OrderedDict
        speaker_texts = OrderedDict()
        for segment in speaker_segments:
            speaker = segment['speaker']
            if speaker not in speaker_texts:
                speaker_texts[speaker] = []
            speaker_texts[speaker].append(segment['text'].strip())
        formatted_text = [f"{speaker}: {' '.join(texts)}" for speaker, texts in speaker_texts.items()]
        return '\n\n'.join(formatted_text)

    def _format_speaker_annotated_srt(self, speaker_segments):
        """Format SRT with speaker annotations"""
        srt_content = []
        for i, segment in enumerate(speaker_segments, 1):
            start_time = self.formatter._seconds_to_srt_time(segment['start'])
            end_time = self.formatter._seconds_to_srt_time(segment['end'])
            
            srt_content.append(f"{i}")
            srt_content.append(f"{start_time} --> {end_time}")
            srt_content.append(f"{segment['speaker']}: {segment['text']}")
            srt_content.append("")
        
        return "\n".join(srt_content)

    def _cleanup_temp_files(self):
        """Clean up temporary files"""
        for file_path in self.temp_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
        self.temp_files = []

    def translate_existing_text(self, text, target_language="en", source_language=None):
        """Translate existing text"""
        try:
            return self.translation_engine.translate_text(text, target_language, source_language)
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

# ================================================================
# SECTION 4: BEAUTIFUL GUI APPLICATION
# ================================================================

class TranscriptionGUI:
    """Beautiful GUI for the transcription system"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.transcription_system = None
        self.dependencies_installed = False
        self.setup_gui()
        self.check_and_install_dependencies()
    
    def setup_gui(self):
        """Setup the main GUI"""
        self.root.title("🏛️ National Assembly of Pakistan - Bilingual Transcription System")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        self.root.configure(bg='#f0f0f0')
        
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        title_label = ttk.Label(title_frame, text="🏛️ National Assembly of Pakistan", 
                               font=('Arial', 18, 'bold'))
        title_label.grid(row=0, column=0)
        
        subtitle_label = ttk.Label(title_frame, text="Intelligent Bilingual Transcription System", 
                                  font=('Arial', 12))
        subtitle_label.grid(row=1, column=0)
        
        # Left panel - Controls
        control_frame = ttk.LabelFrame(main_frame, text="📁 Input Settings", padding="15")
        control_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # File selection
        ttk.Label(control_frame, text="Select Audio/Video File:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        file_frame = ttk.Frame(control_frame)
        file_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        file_frame.columnconfigure(0, weight=1)
        
        self.file_path_var = tk.StringVar()
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, state='readonly')
        self.file_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        self.browse_button = ttk.Button(file_frame, text="Browse", command=self.browse_file)
        self.browse_button.grid(row=0, column=1)
        
        # Language selection
        ttk.Label(control_frame, text="Language Preference:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.language_var = tk.StringVar(value="Auto-detect")
        language_combo = ttk.Combobox(control_frame, textvariable=self.language_var, 
                                     values=["Auto-detect", "English", "Urdu"], state="readonly")
        language_combo.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Model selection
        ttk.Label(control_frame, text="Model Size:").grid(row=4, column=0, sticky=tk.W, pady=(0, 5))
        self.model_var = tk.StringVar(value="medium")
        model_combo = ttk.Combobox(control_frame, textvariable=self.model_var,
                                  values=["tiny", "base", "small", "medium", "large"], state="readonly")
        model_combo.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Processing options
        ttk.Label(control_frame, text="Processing Options:").grid(row=6, column=0, sticky=tk.W, pady=(0, 5))
        
        self.noise_reduction_var = tk.BooleanVar(value=True)
        noise_check = ttk.Checkbutton(control_frame, text="Apply Noise Reduction", 
                                     variable=self.noise_reduction_var)
        noise_check.grid(row=7, column=0, sticky=tk.W, pady=(0, 5))
        
        self.normalize_var = tk.BooleanVar(value=True)
        normalize_check = ttk.Checkbutton(control_frame, text="Normalize Audio", 
                                         variable=self.normalize_var)
        normalize_check.grid(row=8, column=0, sticky=tk.W, pady=(0, 15))
        
        # Translation options
        translation_frame = ttk.LabelFrame(control_frame, text="🌐 Translation Options", padding="10")
        translation_frame.grid(row=9, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.enable_translation_var = tk.BooleanVar(value=False)
        translation_check = ttk.Checkbutton(translation_frame, text="Enable Translation", 
                                          variable=self.enable_translation_var)
        translation_check.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        ttk.Label(translation_frame, text="Translate to:").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.translation_target_var = tk.StringVar(value="English")
        translation_target_combo = ttk.Combobox(translation_frame, textvariable=self.translation_target_var,
                                               values=["English", "Urdu"], state="readonly")
        translation_target_combo.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Transcribe button
        self.transcribe_button = ttk.Button(control_frame, text="🎤 Start Transcription", 
                                          command=self.start_transcription, state='disabled')
        self.transcribe_button.grid(row=10, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Ready")
        ttk.Label(control_frame, textvariable=self.progress_var).grid(row=11, column=0, sticky=tk.W, pady=(0, 5))
        
        self.progress_bar = ttk.Progressbar(control_frame, mode='indeterminate')
        self.progress_bar.grid(row=12, column=0, sticky=(tk.W, tk.E))
        
        # Right panel - Output
        output_frame = ttk.LabelFrame(main_frame, text="📝 Transcription Output", padding="15")
        output_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(1, weight=1)
        
        # Output tabs
        self.notebook = ttk.Notebook(output_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Plain text tab
        plain_frame = ttk.Frame(self.notebook)
        self.notebook.add(plain_frame, text="📝 Plain Text")
        plain_frame.columnconfigure(0, weight=1)
        plain_frame.rowconfigure(0, weight=1)
        
        self.plain_text = scrolledtext.ScrolledText(plain_frame, wrap=tk.WORD, height=15)
        self.plain_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Timestamped text tab
        timestamp_frame = ttk.Frame(self.notebook)
        self.notebook.add(timestamp_frame, text="⏰ Timestamped")
        timestamp_frame.columnconfigure(0, weight=1)
        timestamp_frame.rowconfigure(0, weight=1)
        
        self.timestamp_text = scrolledtext.ScrolledText(timestamp_frame, wrap=tk.WORD, height=15)
        self.timestamp_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # SRT subtitles tab
        srt_frame = ttk.Frame(self.notebook)
        self.notebook.add(srt_frame, text="🎬 SRT Subtitles")
        srt_frame.columnconfigure(0, weight=1)
        srt_frame.rowconfigure(0, weight=1)
        
        self.srt_text = scrolledtext.ScrolledText(srt_frame, wrap=tk.WORD, height=15)
        self.srt_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Translation tab (permanent)
        translation_frame = ttk.Frame(self.notebook)
        self.notebook.add(translation_frame, text="🌐 Translation")
        translation_frame.columnconfigure(0, weight=1)
        translation_frame.rowconfigure(0, weight=1)
        
        self.translation_text = scrolledtext.ScrolledText(translation_frame, wrap=tk.WORD, height=15)
        self.translation_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Metadata tab
        metadata_frame = ttk.Frame(self.notebook)
        self.notebook.add(metadata_frame, text="ℹ️ Metadata")
        metadata_frame.columnconfigure(0, weight=1)
        metadata_frame.rowconfigure(0, weight=1)
        
        self.metadata_text = scrolledtext.ScrolledText(metadata_frame, wrap=tk.WORD, height=15)
        self.metadata_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Save buttons
        button_frame = ttk.Frame(output_frame)
        button_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.save_txt_button = ttk.Button(button_frame, text="💾 Save as TXT", 
                                         command=self.save_as_txt, state='disabled')
        self.save_txt_button.grid(row=0, column=0, padx=(0, 5))
        
        self.save_srt_button = ttk.Button(button_frame, text="💾 Save as SRT", 
                                         command=self.save_as_srt, state='disabled')
        self.save_srt_button.grid(row=0, column=1, padx=5)
        
        self.save_docx_button = ttk.Button(button_frame, text="💾 Save as DOCX", 
                                          command=self.save_as_docx, state='disabled')
        self.save_docx_button.grid(row=0, column=2, padx=(5, 0))
        
        # Translation save buttons (initially disabled)
        self.save_translated_button = ttk.Button(button_frame, text="🌐 Save Translated", 
                                                command=self.save_translated, state='disabled')
        self.save_translated_button.grid(row=1, column=0, padx=(0, 5), pady=(5, 0))
        
        self.save_bilingual_button = ttk.Button(button_frame, text="🔄 Save Bilingual", 
                                               command=self.save_bilingual, state='disabled')
        self.save_bilingual_button.grid(row=1, column=1, padx=5, pady=(5, 0))
        
        self.save_bilingual_srt_button = ttk.Button(button_frame, text="🎬 Save Bilingual SRT", 
                                                   command=self.save_bilingual_srt, state='disabled')
        self.save_bilingual_srt_button.grid(row=1, column=2, padx=(5, 0), pady=(5, 0))
        
        # Status bar
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.status_var = tk.StringVar(value="Installing dependencies... Please wait.")
        status_label = ttk.Label(status_frame, textvariable=self.status_var)
        status_label.grid(row=0, column=0, sticky=tk.W)
    
    def check_and_install_dependencies(self):
        """Check and install dependencies in background"""
        def install_dependencies():
            installer = DependencyInstaller(progress_callback=self.update_progress)
            success = installer.install_all_dependencies()
            
            if success:
                # Import modules after installation
                if import_core_modules():
                    self.dependencies_installed = True
                    self.root.after(0, self.enable_interface)
                else:
                    self.root.after(0, lambda: self.show_error("Failed to import required modules"))
            else:
                self.root.after(0, lambda: self.show_error("Failed to install some dependencies"))
        
        # Start installation in background thread
        threading.Thread(target=install_dependencies, daemon=True).start()
    
    def update_progress(self, message):
        """Update progress message from background thread"""
        self.root.after(0, lambda: self.status_var.set(message))
    
    def enable_interface(self):
        """Enable interface after successful dependency installation"""
        self.status_var.set("✅ Ready to transcribe! Upload an audio/video file to begin.")
        self.transcribe_button.configure(state='normal')
        self.browse_button.configure(state='normal')
    
    def show_error(self, message):
        """Show error message"""
        self.status_var.set(f"❌ Error: {message}")
        messagebox.showerror("Error", message)
    
    def browse_file(self):
        """Browse for audio/video file"""
        file_types = [
            ("All Supported", "*.mp3;*.wav;*.mp4;*.avi;*.m4a;*.ogg;*.flac;*.mov;*.mkv"),
            ("Audio Files", "*.mp3;*.wav;*.m4a;*.ogg;*.flac"),
            ("Video Files", "*.mp4;*.avi;*.mov;*.mkv"),
            ("All Files", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(
            title="Select Audio/Video File",
            filetypes=file_types
        )
        
        if file_path:
            self.file_path_var.set(file_path)
            self.status_var.set("File selected. Ready to transcribe.")
    
    def start_transcription(self):
        """Start transcription process"""
        if not self.file_path_var.get():
            messagebox.showwarning("No File", "Please select an audio/video file first.")
            return
        
        if not self.dependencies_installed:
            messagebox.showerror("Dependencies", "Dependencies are still being installed. Please wait.")
            return
        
        # Start transcription in background thread
        threading.Thread(target=self.transcribe_file, daemon=True).start()
    
    def transcribe_file(self):
        """Transcribe file in background thread"""
        try:
            # Disable button and start progress
            self.root.after(0, lambda: self.transcribe_button.configure(state='disabled'))
            self.root.after(0, lambda: self.progress_bar.start())
            
            # Initialize transcription system
            model_size = self.model_var.get()
            self.transcription_system = TranscriptionSystem(
                model_size=model_size,
                progress_callback=self.update_progress
            )
            
            # Get settings
            file_path = self.file_path_var.get()
            language = None if self.language_var.get() == "Auto-detect" else {
                "English": "en", "Urdu": "ur"
            }.get(self.language_var.get())
            
            # Get translation settings
            translation_target = "en" if self.translation_target_var.get() == "English" else "ur"
            
            # Transcribe
            result = self.transcription_system.transcribe_file(
                file_path=file_path,
                language=language,
                noise_reduction=self.noise_reduction_var.get(),
                normalize_audio=self.normalize_var.get(),
                enable_translation=self.enable_translation_var.get(),
                translation_target=translation_target
            )
            
            # Update GUI with results
            self.root.after(0, lambda: self.display_results(result))
            
        except Exception as e:
            self.root.after(0, lambda: self.show_error(str(e)))
        finally:
            self.root.after(0, lambda: self.progress_bar.stop())
            self.root.after(0, lambda: self.transcribe_button.configure(state='normal'))
    
    def display_results(self, result):
        """Display transcription results"""
        if not result['success']:
            self.show_error(result['error'])
            return
        
        # Clear previous results
        self.plain_text.delete(1.0, tk.END)
        self.timestamp_text.delete(1.0, tk.END)
        self.srt_text.delete(1.0, tk.END)
        self.translation_text.delete(1.0, tk.END)
        self.metadata_text.delete(1.0, tk.END)
        
        # Display results
        transcription = result['transcription']
        # Use mixed font insertion for plain text
        self.set_output_fonts(self.plain_text)
        self.insert_mixed_urdu_english(self.plain_text, transcription['plain_text'])
        self.timestamp_text.insert(1.0, transcription['timestamped_text'])
        self.srt_text.insert(1.0, transcription['srt_subtitles'])
        
        # Display translation results if available
        if result.get('translated_segments'):
            # Display translated content in the translation tab
            if 'translated_text' in transcription:
                self.set_output_fonts(self.translation_text)
                self.insert_mixed_urdu_english(self.translation_text, transcription['translated_text'])
        else:
            # Show message that translation is not available
            self.translation_text.insert(1.0, "Translation not available.\n\nTo enable translation:\n1. Check 'Enable Translation' in the left panel\n2. Choose target language\n3. Run transcription again.")
        
        # Display metadata
        metadata = result['metadata']
        metadata_str = "\n".join([f"{k}: {v}" for k, v in metadata.items()])
        self.metadata_text.insert(1.0, metadata_str)
        
        # Enable save buttons
        self.save_txt_button.configure(state='normal')
        self.save_srt_button.configure(state='normal')
        self.save_docx_button.configure(state='normal')
        
        # Enable translation save buttons if translation is available
        if result.get('translated_segments'):
            self.save_translated_button.configure(state='normal')
            self.save_bilingual_button.configure(state='normal')
            self.save_bilingual_srt_button.configure(state='normal')
        else:
            self.save_translated_button.configure(state='disabled')
            self.save_bilingual_button.configure(state='disabled')
            self.save_bilingual_srt_button.configure(state='disabled')
        
        # Store results for saving
        self.current_results = result
        
        # Update status
        self.status_var.set("Transcription completed successfully!")
        
        # Show success message
        messagebox.showinfo("Success", "Transcription completed successfully!")
    
    def save_as_txt(self):
        """Save transcription as text file"""
        if not hasattr(self, 'current_results'):
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save as Text File",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.current_results['transcription']['plain_text'])
                messagebox.showinfo("Saved", f"Transcription saved as: {file_path}")
                self.status_var.set(f"✅ Saved as: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")
    
    def save_as_srt(self):
        """Save transcription as SRT subtitle file"""
        if not hasattr(self, 'current_results'):
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save as SRT Subtitle File",
            defaultextension=".srt",
            filetypes=[("SRT Files", "*.srt"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.current_results['transcription']['srt_subtitles'])
                messagebox.showinfo("Saved", f"SRT subtitles saved as: {file_path}")
                self.status_var.set(f"✅ Saved as: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")
    
    def save_as_docx(self):
        """Save transcription as Word document"""
        if not hasattr(self, 'current_results'):
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save as Word Document",
            defaultextension=".docx",
            filetypes=[("Word Documents", "*.docx"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                # Create Word document
                doc = Document()
                
                # Add title
                filename = self.current_results['metadata']['filename']
                title = doc.add_heading(f'National Assembly Transcription - {filename}', 0)
                
                # Add metadata
                doc.add_heading('Meeting Information', level=1)
                metadata = self.current_results['metadata']
                for key, value in metadata.items():
                    doc.add_paragraph(f"{key}: {value}")
                
                # Add page break
                doc.add_page_break()
                
                # Add transcription
                doc.add_heading('Transcription', level=1)
                doc.add_paragraph(self.current_results['transcription']['plain_text'])
                
                # Save document
                doc.save(file_path)
                messagebox.showinfo("Saved", f"Word document saved as: {file_path}")
                self.status_var.set(f"✅ Saved as: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save document: {str(e)}")
    
    def save_translated(self):
        """Save translated text as plain text"""
        if not hasattr(self, 'current_results') or not self.current_results.get('translated_segments'):
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Translated Text",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.current_results['transcription']['translated_text'])
                messagebox.showinfo("Saved", f"Translated text saved as: {file_path}")
                self.status_var.set(f"✅ Saved as: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")
    
    def save_bilingual(self):
        """Save bilingual text as plain text"""
        if not hasattr(self, 'current_results') or not self.current_results.get('translated_segments'):
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Bilingual Text",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.current_results['transcription']['bilingual_text'])
                messagebox.showinfo("Saved", f"Bilingual text saved as: {file_path}")
                self.status_var.set(f"✅ Saved as: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")
    
    def save_bilingual_srt(self):
        """Save bilingual SRT subtitles"""
        if not hasattr(self, 'current_results') or not self.current_results.get('translated_segments'):
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Bilingual SRT",
            defaultextension=".srt",
            filetypes=[("SRT Files", "*.srt"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.current_results['transcription']['bilingual_srt'])
                messagebox.showinfo("Saved", f"Bilingual SRT saved as: {file_path}")
                self.status_var.set(f"✅ Saved as: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")

    def run(self):
        """Run the GUI application"""
        try:
            # Set window icon (if available)
            try:
                self.root.iconbitmap('icon.ico')  # Add your icon file
            except:
                pass
            
            # Center window on screen
            self.center_window()
            
            # Add about menu
            self.create_menu()
            
            # Start the GUI
            self.root.mainloop()
            
        except Exception as e:
            messagebox.showerror("Fatal Error", f"Application error: {str(e)}")
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_menu(self):
        """Create application menu"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Audio/Video...", command=self.browse_file, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="Save as TXT...", command=self.save_as_txt, accelerator="Ctrl+S")
        file_menu.add_command(label="Save as SRT...", command=self.save_as_srt)
        file_menu.add_command(label="Save as DOCX...", command=self.save_as_docx)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Clear Output", command=self.clear_output)
        tools_menu.add_command(label="Check Dependencies", command=self.check_dependencies)
        tools_menu.add_separator()
        tools_menu.add_command(label="Translate Text", command=self.show_translation_dialog)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        help_menu.add_command(label="Usage Guide", command=self.show_usage_guide)
        
        # Keyboard shortcuts
        self.root.bind('<Control-o>', lambda e: self.browse_file())
        self.root.bind('<Control-s>', lambda e: self.save_as_txt())
        self.root.bind('<Control-q>', lambda e: self.root.quit())
    
    def clear_output(self):
        """Clear all output text areas"""
        self.plain_text.delete(1.0, tk.END)
        self.timestamp_text.delete(1.0, tk.END)
        self.srt_text.delete(1.0, tk.END)
        self.translation_text.delete(1.0, tk.END)
        self.metadata_text.delete(1.0, tk.END)
        
        # Disable save buttons
        self.save_txt_button.configure(state='disabled')
        self.save_srt_button.configure(state='disabled')
        self.save_docx_button.configure(state='disabled')
        self.save_translated_button.configure(state='disabled')
        self.save_bilingual_button.configure(state='disabled')
        self.save_bilingual_srt_button.configure(state='disabled')
        
        # Clear stored results
        if hasattr(self, 'current_results'):
            delattr(self, 'current_results')
        
        self.status_var.set("Output cleared. Ready for new transcription.")
    
    def check_dependencies(self):
        """Manual dependency check"""
        def check_deps():
            installer = DependencyInstaller(progress_callback=self.update_progress)
            success = installer.install_all_dependencies()
            
            if success:
                self.root.after(0, lambda: messagebox.showinfo("Dependencies", 
                    "✅ All dependencies are installed and ready!"))
            else:
                self.root.after(0, lambda: messagebox.showerror("Dependencies", 
                    "❌ Some dependencies failed to install. Check console for details."))
        
        threading.Thread(target=check_deps, daemon=True).start()
    
    def show_about(self):
        """Show about dialog"""
        about_text = """
🏛️ National Assembly of Pakistan
Bilingual Transcription System

Version: 2.0
Developed for: Parliamentary Documentation

Features:
• Support for Urdu and English
• Audio/Video file processing
• Multiple output formats
• Advanced audio preprocessing
• Beautiful desktop interface

Technology:
• OpenAI Whisper for transcription
• Python tkinter for GUI
• Advanced audio processing

© 2024 National Assembly of Pakistan
        """
        
        about_window = tk.Toplevel(self.root)
        about_window.title("About")
        about_window.geometry("400x500")
        about_window.resizable(False, False)
        
        # Center the about window
        about_window.transient(self.root)
        about_window.grab_set()
        
        text_widget = scrolledtext.ScrolledText(about_window, wrap=tk.WORD, 
                                               font=('Arial', 10), padx=20, pady=20)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(1.0, about_text)
        text_widget.configure(state='disabled')
        
        ok_button = ttk.Button(about_window, text="OK", command=about_window.destroy)
        ok_button.pack(pady=(0, 20))
    
    def show_usage_guide(self):
        """Show usage guide"""
        guide_text = """
📋 Usage Guide - National Assembly Transcription System

Getting Started:
1. Wait for dependencies to install (first run only)
2. Click 'Browse' to select your audio/video file
3. Choose language preference (Auto-detect recommended)
4. Select model size (medium recommended for balance)
5. Configure processing options
6. Enable translation if needed (optional)
7. Click 'Start Transcription'

Supported Formats:
• Audio: MP3, WAV, M4A, AAC, OGG, FLAC
• Video: MP4, AVI, MOV, MKV, WMV

Model Sizes:
• Tiny: Fastest, least accurate
• Base: Fast, good for simple audio
• Small: Balanced speed and accuracy
• Medium: Recommended for most use cases
• Large: Best accuracy, slower processing

Processing Options:
• Noise Reduction: Removes background noise
• Normalize Audio: Balances audio levels

Translation Features:
• Enable Translation: Automatically translate transcribed text
• Translate to: Choose target language (English or Urdu)
• Works with both Urdu and English source text
• Provides multiple output formats for translations

Output Formats:
• Plain Text: Simple transcription
• Timestamped: Text with time markers
• SRT Subtitles: Standard subtitle format
• Translated Text: Translation only
• Bilingual Text: Original + translation side by side
• Bilingual SRT: Subtitles with both languages
• Metadata: Processing information

Translation Options:
• Urdu to English: Translate Urdu speech to English text
• English to Urdu: Translate English speech to Urdu text
• Auto-detection: Automatically detect source language
• Manual selection: Specify source language for better accuracy

Tips for Best Results:
• Use clear, high-quality audio
• Minimize background noise
• Speaker should be close to microphone
• For mixed Urdu/English, use Auto-detect
• Translation works best with clear, well-articulated speech
• For technical terms, consider manual review of translations

Standalone Translation:
• Use Tools > Translate Text for translating existing text
• No audio file required
• Supports both Urdu and English text
• Useful for translating documents or notes

Troubleshooting:
• If transcription fails, try smaller model size
• Check file format is supported
• Ensure adequate disk space
• Restart application if needed
• Translation requires internet connection
• If translation fails, check internet connectivity

Command Line Usage:
• Basic: python script.py audio_file.mp3
• With translation: python script.py audio_file.mp3 --translate --translate-to en
• Batch processing: python script.py file.mp3 --output /path/to/output --translate

Contact IT Department for technical support.
        """
        
        guide_window = tk.Toplevel(self.root)
        guide_window.title("Usage Guide")
        guide_window.geometry("600x700")
        
        # Center the guide window
        guide_window.transient(self.root)
        guide_window.grab_set()
        
        text_widget = scrolledtext.ScrolledText(guide_window, wrap=tk.WORD, 
                                               font=('Arial', 10), padx=20, pady=20)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_widget.insert(1.0, guide_text)
        text_widget.configure(state='disabled')
        
        ok_button = ttk.Button(guide_window, text="OK", command=guide_window.destroy)
        ok_button.pack(pady=(0, 20))

    def set_output_fonts(self, widget):
        # Set up font tags for Urdu (Nastaliq) and English (Calibri)
        nastaliq_fonts = ["Jameel Noori Nastaleeq", "Noto Nastaliq Urdu", "Mehr Nastaliq Web"]
        available_fonts = list(tkfont.families())
        for f in nastaliq_fonts:
            if f in available_fonts:
                urdu_font = (f, 16)
                break
        else:
            urdu_font = ("Arial", 16)  # fallback
        if "Calibri" in available_fonts:
            eng_font = ("Calibri", 14)
        else:
            eng_font = ("Arial", 14)
        widget.tag_configure("urdu", font=urdu_font, justify='right', lmargin1=10, rmargin=10)
        widget.tag_configure("eng", font=eng_font, justify='left', lmargin1=10, rmargin=10)

    def insert_mixed_urdu_english(self, widget, text):
        import re
        # Split text into lines to preserve line-by-line output
        lines = text.splitlines()
        urdu_re = re.compile(r'[\u0600-\u06FF]')
        eng_re = re.compile(r'[a-zA-Z]')
        for line in lines:
            # Split line into segments of Urdu and English
            segments = re.findall(r'([\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]+|[a-zA-Z0-9.,;:!\?"\'\-\(\)\[\]\{\}<>/\\]+|\s+|[^\s\w])', line)
            for segment in segments:
                if urdu_re.search(segment):
                    widget.insert(tk.END, segment, "urdu")
                elif eng_re.search(segment):
                    widget.insert(tk.END, segment, "eng")
                else:
                    widget.insert(tk.END, segment)
            widget.insert(tk.END, "\n")

    def show_translation_dialog(self):
        """Show a dialog for translating existing text"""
        translate_window = tk.Toplevel(self.root)
        translate_window.title("Translate Text")
        translate_window.geometry("600x400")
        
        ttk.Label(translate_window, text="Enter text to translate:").pack(pady=(10, 5))
        
        self.translate_text_var = tk.StringVar()
        self.translate_text_entry = ttk.Entry(translate_window, textvariable=self.translate_text_var, width=50)
        self.translate_text_entry.pack(pady=(0, 10))
        
        ttk.Label(translate_window, text="Translate to:").pack(pady=(0, 5))
        self.translate_target_var = tk.StringVar(value="English")
        translate_target_combo = ttk.Combobox(translate_window, textvariable=self.translate_target_var,
                                               values=["English", "Urdu"], state="readonly")
        translate_target_combo.pack(pady=(0, 10))
        
        ttk.Label(translate_window, text="Source Language (leave empty for auto-detect):").pack(pady=(0, 5))
        self.translate_source_var = tk.StringVar()
        translate_source_combo = ttk.Combobox(translate_window, textvariable=self.translate_source_var,
                                               values=["English", "Urdu", "Auto-detect"], state="readonly")
        translate_source_combo.pack(pady=(0, 10))
        
        ttk.Button(translate_window, text="Translate", command=self.perform_translation).pack(pady=(10, 0))
        
        translate_window.transient(self.root)
        translate_window.grab_set()

    def perform_translation(self):
        """Perform the translation based on the dialog inputs"""
        text_to_translate = self.translate_text_var.get()
        target_language = self.translate_target_var.get()
        source_language = self.translate_source_var.get()

        if not text_to_translate:
            messagebox.showwarning("No Text", "Please enter text to translate.")
            return

        if not self.dependencies_installed:
            messagebox.showerror("Dependencies", "Dependencies are not installed. Please install them first.")
            return

        # Start translation in background thread
        threading.Thread(target=self.translate_existing_text_thread, args=(text_to_translate, target_language, source_language), daemon=True).start()

    def translate_existing_text_thread(self, text, target_language, source_language):
        """Thread for performing translation in the background"""
        self.root.after(0, lambda: self.progress_bar.start())
        self.root.after(0, lambda: self.transcribe_button.configure(state='disabled')) # Disable transcribe button during translation

        try:
            translation_result = self.transcription_system.translate_existing_text(
                text=text,
                target_language=target_language,
                source_language=source_language
            )

            self.root.after(0, lambda: self.display_translation_results(translation_result))
        except Exception as e:
            self.root.after(0, lambda: self.show_error(f"Translation failed: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.progress_bar.stop())
            self.root.after(0, lambda: self.transcribe_button.configure(state='normal')) # Re-enable transcribe button

    def display_translation_results(self, result):
        """Display translation results"""
        if not result['success']:
            messagebox.showerror("Translation Error", result['error'])
            return

        # Clear previous results
        self.plain_text.delete(1.0, tk.END)
        self.timestamp_text.delete(1.0, tk.END)
        self.srt_text.delete(1.0, tk.END)
        self.translation_text.delete(1.0, tk.END)
        self.metadata_text.delete(1.0, tk.END)

        # Display translation result in the translation tab
        self.set_output_fonts(self.translation_text)
        self.insert_mixed_urdu_english(self.translation_text, result['translated_text'])

        # No timestamps or SRT for direct translation
        self.timestamp_text.insert(1.0, "")
        self.srt_text.insert(1.0, "")

        # Display metadata
        metadata = {
            'filename': "Translation",
            'transcription_date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'detected_language': result['source_language'],
            'duration': "N/A",
            'model_used': "Google Translate",
            'system': "National Assembly Transcription System v2.0"
        }
        metadata_str = "\n".join([f"{k}: {v}" for k, v in metadata.items()])
        self.metadata_text.insert(1.0, metadata_str)

        # Enable save buttons
        self.save_txt_button.configure(state='disabled') # No plain text for direct translation
        self.save_srt_button.configure(state='disabled') # SRT is not applicable for direct translation
        self.save_docx_button.configure(state='disabled') # DOCX is not applicable for direct translation

        # Enable translation save buttons
        self.save_translated_button.configure(state='normal')
        self.save_bilingual_button.configure(state='disabled') # Bilingual is not applicable for direct translation
        self.save_bilingual_srt_button.configure(state='disabled') # Bilingual SRT is not applicable for direct translation

        self.current_results = {'transcription': {'translated_text': result['translated_text']}, 'metadata': metadata}
        self.status_var.set("Translation completed successfully!")
        messagebox.showinfo("Translation Complete", "Translation completed successfully!")

# ================================================================
# SECTION 5: MAIN APPLICATION LAUNCHER
# ================================================================

def main():
    """Main application entry point"""
    try:
        print("🏛️ National Assembly of Pakistan")
        print("📝 Bilingual Transcription System v2.0")
        print("=" * 50)
        print("🚀 Starting desktop application...")
        
        # Create and run the GUI application
        app = TranscriptionGUI()
        app.run()
        
    except Exception as e:
        print(f"❌ Fatal error: {str(e)}")
        try:
            import tkinter.messagebox as msgbox
            msgbox.showerror("Fatal Error", f"Application failed to start:\n{str(e)}")
        except:
            pass

# ================================================================
# SECTION 6: COMMAND LINE INTERFACE (OPTIONAL)
# ================================================================

def command_line_interface():
    """Command line interface for batch processing"""
    import argparse
    
    parser = argparse.ArgumentParser(description='National Assembly Transcription System')
    parser.add_argument('input_file', help='Input audio/video file path')
    parser.add_argument('--language', choices=['en', 'ur', 'auto'], default='auto',
                       help='Language preference (default: auto)')
    parser.add_argument('--model', choices=['tiny', 'base', 'small', 'medium', 'large'], 
                       default='medium', help='Whisper model size (default: medium)')
    parser.add_argument('--output', help='Output directory (default: current directory)')
    parser.add_argument('--no-noise-reduction', action='store_true',
                       help='Disable noise reduction')
    parser.add_argument('--no-normalize', action='store_true',
                       help='Disable audio normalization')
    parser.add_argument('--translate', action='store_true',
                       help='Enable translation')
    parser.add_argument('--translate-to', choices=['en', 'ur'], default='en',
                       help='Target language for translation (default: en)')
    
    args = parser.parse_args()
    
    # Check if file exists
    if not os.path.exists(args.input_file):
        print(f"❌ Error: File not found: {args.input_file}")
        return
    
    # Install dependencies if needed
    print("🔧 Checking dependencies...")
    installer = DependencyInstaller()
    if not installer.install_all_dependencies():
        print("❌ Failed to install dependencies")
        return
    
    # Import modules
    if not import_core_modules():
        print("❌ Failed to import required modules")
        return
    
    print(f"🎤 Processing file: {args.input_file}")
    
    # Initialize transcription system
    system = TranscriptionSystem(model_size=args.model)
    
    # Set language
    language = None if args.language == 'auto' else args.language
    
    # Transcribe
    result = system.transcribe_file(
        file_path=args.input_file,
        language=language,
        noise_reduction=not args.no_noise_reduction,
        normalize_audio=not args.no_normalize,
        enable_translation=args.translate,
        translation_target=args.translate_to
    )
    
    if not result['success']:
        print(f"❌ Transcription failed: {result['error']}")
        return
    
    # Save outputs
    output_dir = args.output or os.path.dirname(args.input_file) or '.'
    base_name = os.path.splitext(os.path.basename(args.input_file))[0]
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save text file
    txt_path = os.path.join(output_dir, f"{base_name}_{timestamp}.txt")
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(result['transcription']['plain_text'])
    print(f"✅ Plain text saved: {txt_path}")
    
    # Save SRT file
    srt_path = os.path.join(output_dir, f"{base_name}_{timestamp}.srt")
    with open(srt_path, 'w', encoding='utf-8') as f:
        f.write(result['transcription']['srt_subtitles'])
    print(f"✅ SRT subtitles saved: {srt_path}")
    
    # Save timestamped text
    ts_path = os.path.join(output_dir, f"{base_name}_{timestamp}_timestamped.txt")
    with open(ts_path, 'w', encoding='utf-8') as f:
        f.write(result['transcription']['timestamped_text'])
    print(f"✅ Timestamped text saved: {ts_path}")
    
    # Save translation files if translation was enabled
    if args.translate and result.get('translated_segments'):
        # Save translated text
        translated_txt_path = os.path.join(output_dir, f"{base_name}_{timestamp}_translated.txt")
        with open(translated_txt_path, 'w', encoding='utf-8') as f:
            f.write(result['transcription']['translated_text'])
        print(f"✅ Translated text saved: {translated_txt_path}")
        
        # Save bilingual text
        bilingual_txt_path = os.path.join(output_dir, f"{base_name}_{timestamp}_bilingual.txt")
        with open(bilingual_txt_path, 'w', encoding='utf-8') as f:
            f.write(result['transcription']['bilingual_text'])
        print(f"✅ Bilingual text saved: {bilingual_txt_path}")
        
        # Save bilingual SRT
        bilingual_srt_path = os.path.join(output_dir, f"{base_name}_{timestamp}_bilingual.srt")
        with open(bilingual_srt_path, 'w', encoding='utf-8') as f:
            f.write(result['transcription']['bilingual_srt'])
        print(f"✅ Bilingual SRT saved: {bilingual_srt_path}")
    
    # Print metadata
    print(f"\n📊 Transcription Summary:")
    for key, value in result['metadata'].items():
        print(f"   {key}: {value}")

# ================================================================
# SECTION 7: APPLICATION ENTRY POINT
# ================================================================

if __name__ == "__main__":
    # Check if running from command line with arguments
    if len(sys.argv) > 1:
        command_line_interface()
    else:
        main()

# ================================================================
# ADDITIONAL UTILITIES
# ================================================================

def create_desktop_shortcut():
    """Create desktop shortcut (Windows only)"""
    try:
        import winshell
        from win32com.client import Dispatch
        
        desktop = winshell.desktop()
        path = os.path.join(desktop, "NA Transcription System.lnk")
        target = sys.executable
        wDir = os.path.dirname(os.path.abspath(__file__))
        icon = os.path.abspath(__file__)
        
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(path)
        shortcut.Targetpath = target
        shortcut.Arguments = f'"{os.path.abspath(__file__)}"'
        shortcut.WorkingDirectory = wDir
        shortcut.IconLocation = icon
        shortcut.save()
        
        print(f"✅ Desktop shortcut created: {path}")
    except ImportError:
        print("⚠️ Desktop shortcut creation requires pywin32 package")
    except Exception as e:
        print(f"❌ Failed to create desktop shortcut: {str(e)}")

def check_system_requirements():
    """Check system requirements"""
    print("🔍 Checking system requirements...")
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print("❌ Python 3.8 or higher required")
        return False
    else:
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Check available disk space
    import shutil
    disk_usage = shutil.disk_usage('.')
    free_gb = disk_usage.free / (1024**3)
    if free_gb < 2:
        print(f"⚠️ Low disk space: {free_gb:.1f} GB available (2GB+ recommended)")
    else:
        print(f"✅ Disk space: {free_gb:.1f} GB available")
    
    # Check RAM (approximate)
    try:
        import psutil
        ram_gb = psutil.virtual_memory().total / (1024**3)
        if ram_gb < 4:
            print(f"⚠️ Low RAM: {ram_gb:.1f} GB (4GB+ recommended)")
        else:
            print(f"✅ RAM: {ram_gb:.1f} GB")
    except ImportError:
        print("ℹ️ Install 'psutil' for RAM check")
    
    return True

# Run system check on import
if __name__ == "__main__":
    check_system_requirements()

print("\n" + "="*60)
print("🚀 APPLICATION READY!")
print("📌 Run this file directly to start the GUI application")
print("📌 Use command line arguments for batch processing")
print("📌 First run will install required dependencies automatically")
print("="*60)