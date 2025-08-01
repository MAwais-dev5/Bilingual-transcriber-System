import { useState, useEffect, useCallback } from 'react';
import { Toaster, toast } from 'react-hot-toast';
import { 
  Upload, 
  Mic, 
  FileText, 
  Download, 
  Settings, 
  Languages, 
  Volume2, 
  CheckCircle, 
  AlertCircle,
  Loader2,
  Play,
  Pause,
  RotateCcw,
  Monitor,
  Plus,
  RefreshCw,
  X
} from 'lucide-react';
import FileUpload from './components/FileUpload';
import TranscriptionResults from './components/TranscriptionResults';
import ProgressIndicator from './components/ProgressIndicator';
import SettingsPanel from './components/SettingsPanel';
import AnalyticsDashboard from './components/AnalyticsDashboard';
import ExportOptions from './components/ExportOptions';
import SystemMonitor from './components/SystemMonitor';
import { transcribeAPI } from './services/api';
import { replaceSpeakerNames } from './components/TranscriptionResults';
import nationalAssemblyLogo from './assets/Logo_National_Assembly_of_Pakistan.png';
import AboutModal from './components/AboutModal';

function App() {
  const [file, setFile] = useState(null);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [isTranslating, setIsTranslating] = useState(false);
  const [progress, setProgress] = useState([]);
  const [results, setResults] = useState(null);
  const [translationResults, setTranslationResults] = useState(null);
  const [settings, setSettings] = useState({
    language: 'auto',
    noiseReduction: true,
    normalizeAudio: true,
    modelSize: 'medium',
    enableSpeakerDiarization: true  // Phase 1 enhancement
  });
  const [showSettings, setShowSettings] = useState(false);
  const [isInitialized, setIsInitialized] = useState(false);
  const [aboutOpen, setAboutOpen] = useState(false);
  const [showSystemMonitor, setShowSystemMonitor] = useState(false);
  
  // New state for session management
  const [sessionHistory, setSessionHistory] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [showSessionHistory, setShowSessionHistory] = useState(false);

  // Generate unique session ID
  const generateSessionId = () => {
    return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  };

  // Save current session to server storage
  const saveCurrentSession = async () => {
    try {
      if (results || translationResults) {
        console.log('Saving current session...', { 
          hasResults: !!results, 
          hasTranslation: !!translationResults,
          sessionId: currentSessionId 
        });
        
        const currentSession = {
          id: currentSessionId || generateSessionId(),
          timestamp: new Date().toISOString(),
          fileName: file?.name || 'Unknown',
          hasTranscription: !!results,
          hasTranslation: !!translationResults,
          transcriptionText: results?.plain_text?.substring(0, 100) + '...' || '',
          translationText: translationResults?.translated_text?.substring(0, 100) + '...' || '',
          fileSize: file?.size || 0,
          duration: results?.metadata?.duration || 'Unknown',
          language: results?.metadata?.detected_language || 'Auto-detected',
          // Store full results for restoration
          transcription_results: results,
          translation_results: translationResults
        };
        
        try {
          const response = await transcribeAPI.saveSession(currentSession);
          console.log('Session saved successfully:', response);
        } catch (error) {
          console.error('Could not save session to server:', error);
        }
      } else {
        console.log('No results to save for current session');
      }
    } catch (error) {
      console.error('Error saving current session:', error);
    }
  };

  // Start a new transcription session
  const startNewSession = async () => {
    try {
      // Save current session to server storage if it has results
      await saveCurrentSession();
      
      // Clear session on backend if we have a file
      if (file) {
        try {
          await transcribeAPI.clearSession({ filepath: file.path || file.name });
        } catch (error) {
          console.warn('Could not clear session on backend:', error);
        }
      }
      
      const sessionId = generateSessionId();
      setCurrentSessionId(sessionId);
      setFile(null);
      setResults(null);
      setTranslationResults(null);
      setProgress([]);
      setIsTranscribing(false);
      setIsTranslating(false);
      
      toast.success('New transcription session started!');
    } catch (error) {
      console.error('Error starting new session:', error);
      toast.error('Failed to start new session');
    }
  };

  // Load a previous session
  const loadSession = async (session) => {
    try {
      setCurrentSessionId(session.id);
      
      // Try to load the full session data from server
      try {
        const sessionData = await transcribeAPI.getSession(session.id);
        console.log('Loaded session data:', sessionData);
        
        if (sessionData.success && sessionData.session) {
          // Restore session data if available
          const fullSession = sessionData.session;
          
          // Note: We can't restore the actual file, but we can restore the results
          if (fullSession.transcription_results) {
            setResults(fullSession.transcription_results);
            toast.success(`Session loaded: ${session.fileName} - Transcription results restored`);
          } else if (fullSession.translation_results) {
            setTranslationResults(fullSession.translation_results);
            toast.success(`Session loaded: ${session.fileName} - Translation results restored`);
          } else {
            toast.info(`Session loaded: ${session.fileName} (metadata only)`);
          }
        } else {
          toast.info(`Session loaded: ${session.fileName} (metadata only)`);
        }
      } catch (error) {
        console.warn('Could not load full session data:', error);
        toast.info(`Session loaded: ${session.fileName} (metadata only)`);
      }
    } catch (error) {
      console.error('Error loading session:', error);
      toast.error('Failed to load session');
    }
  };

  // Clear current session completely
  const clearCurrentSession = async () => {
    try {
      // Clear session on backend if we have a file
      if (file) {
        try {
          await transcribeAPI.clearSession({ filepath: file.path || file.name });
        } catch (error) {
          console.warn('Could not clear session on backend:', error);
        }
      }
      
      setFile(null);
      setResults(null);
      setTranslationResults(null);
      setProgress([]);
      setIsTranscribing(false);
      setIsTranslating(false);
      setCurrentSessionId(null);
      toast.success('Current session cleared!');
    } catch (error) {
      console.error('Error clearing session:', error);
      toast.error('Failed to clear session');
    }
  };

  // Load sessions from server storage
  const loadSessionsFromServer = async () => {
    try {
      const response = await transcribeAPI.getSessions();
      if (response.success) {
        setSessionHistory(response.sessions || []);
        console.log(`Loaded ${response.total} sessions from server`);
      }
    } catch (error) {
      console.error('Error loading sessions from server:', error);
      // Fallback to empty array
      setSessionHistory([]);
    }
  };

  // Initialize the transcription system
  useEffect(() => {
    const initializeSystem = async (retryCount = 0) => {
      try {
        console.log(`Initializing transcription system... (attempt ${retryCount + 1})`);
        const response = await transcribeAPI.initialize();
        console.log('Initialization response:', response);
        
        if (response.success) {
          setIsInitialized(true);
          toast.success('Transcription system ready!');
        } else {
          console.error('Initialization failed:', response.message || response.error);
          
          // Retry up to 2 times with delay
          if (retryCount < 2) {
            console.log(`Retrying initialization in 3 seconds...`);
            setTimeout(() => initializeSystem(retryCount + 1), 3000);
            return;
          }
          
          toast.error(response.message || response.error || 'Failed to initialize transcription system');
        }
      } catch (error) {
        console.error('Initialization error:', error);
        
        // Retry up to 2 times with delay
        if (retryCount < 2) {
          console.log(`Retrying initialization in 3 seconds...`);
          setTimeout(() => initializeSystem(retryCount + 1), 3000);
          return;
        }
        
        toast.error('Error initializing system: ' + (error.message || 'Unknown error'));
      }
    };

    initializeSystem();
  }, []);

  // Poll for system status updates
  useEffect(() => {
    if (isInitialized) return;

    const interval = setInterval(async () => {
      try {
        const response = await transcribeAPI.getStatus();
        if (response.transcription_system_ready) {
          setIsInitialized(true);
          toast.success('Transcription system ready!');
        }
      } catch (error) {
        console.error('Status polling error:', error);
      }
    }, 3000);

    return () => clearInterval(interval);
  }, [isInitialized]);

  // Poll for progress updates
  useEffect(() => {
    if (!isTranscribing && !isTranslating) return;

    const interval = setInterval(async () => {
      try {
        const response = await transcribeAPI.getProgress();
        if (response.messages && response.messages.length > 0) {
          setProgress(prev => [...prev, ...response.messages]);
          
          // Check for completion
          const completeMessage = response.messages.find(msg => msg.type === 'complete');
          if (completeMessage) {
            if (isTranscribing) {
              setIsTranscribing(false);
              setResults(completeMessage.result);
              toast.success('Transcription completed!');
              saveCurrentSession(); // Save on completion
            } else if (isTranslating) {
              setIsTranslating(false);
              setTranslationResults(completeMessage.result);
              toast.success('Translation completed!');
              saveCurrentSession(); // Save on completion
            }
          }
          
          // Check for errors
          const errorMessage = response.messages.find(msg => msg.type === 'error');
          if (errorMessage) {
            if (isTranscribing) {
              setIsTranscribing(false);
              toast.error(`Transcription failed: ${errorMessage.error}`);
            } else if (isTranslating) {
              setIsTranslating(false);
              toast.error(`Translation failed: ${errorMessage.error}`);
            }
          }
        }
      } catch (error) {
        console.error('Progress polling error:', error);
      }
    }, 1000);

    return () => clearInterval(interval);
  }, [isTranscribing, isTranslating]);

  // Load sessions from server on app startup
  useEffect(() => {
    loadSessionsFromServer();
  }, []);

  const handleFileUpload = useCallback((uploadedFile) => {
    setFile(uploadedFile);
    
    if (uploadedFile) {
      // New file uploaded - clear previous results
      setResults(null);
      setTranslationResults(null);
      setProgress([]);
      
      // Generate new session ID if not already set
      if (!currentSessionId) {
        setCurrentSessionId(generateSessionId());
      }
      
      toast.success(`File "${uploadedFile.name}" uploaded successfully`);
    } else {
      // File removed - clear everything
      setResults(null);
      setTranslationResults(null);
      setProgress([]);
      setCurrentSessionId(null);
      
      toast.info('File removed. Ready for new upload.');
    }
  }, [currentSessionId]);

  const handleTranscribe = async () => {
    if (!file) {
      toast.error('Please select a file first');
      return;
    }

    // Check if we have previous results and warn user
    if (results || translationResults) {
      const hasResults = results ? 'transcription' : '';
      const hasTranslation = translationResults ? 'translation' : '';
      const both = results && translationResults ? 'transcription and translation' : `${hasResults}${hasResults && hasTranslation ? ' and ' : ''}${hasTranslation}`;
      
      if (!window.confirm(`Starting a new transcription will clear the current ${both} results. Do you want to continue?`)) {
        return;
      }
    }

    // Check system status before proceeding
    try {
      const statusResponse = await transcribeAPI.getStatus();
      if (!statusResponse.transcription_system_ready) {
        toast.error('Transcription system is still initializing. Please wait a moment and try again.');
        return;
      }
    } catch (error) {
      toast.error('Unable to check system status');
      return;
    }

    setIsTranscribing(true);
    setProgress([]);
    setResults(null);
    setTranslationResults(null); // Clear previous translation results

    try {
      // Upload file
      const uploadResponse = await transcribeAPI.uploadFile(file);
      if (!uploadResponse.success) {
        throw new Error(uploadResponse.error);
      }

      // Start transcription with Phase 1 enhancements
      const transcribeResponse = await transcribeAPI.transcribe({
        filepath: uploadResponse.filepath,
        ...settings,
        enable_speaker_diarization: settings.enableSpeakerDiarization
      });

      if (!transcribeResponse.success) {
        throw new Error(transcribeResponse.error);
      }

      toast.success('Transcription started!');
    } catch (error) {
      setIsTranscribing(false);
      
      // Handle specific error cases
      if (error.response?.status === 503) {
        toast.error('Transcription system is still initializing. Please wait a moment and try again.');
      } else {
        toast.error(`Error: ${error.message}`);
      }
      
      console.error('Transcription error:', error);
    }
  };

  const handleDownload = async (format) => {
    if (!results) return;

    // Speaker Annotated Text (original)
    if (format === 'speaker_txt') {
      // Use the current speakerNameMap from TranscriptionResults if possible
      // For simplicity, extract from window if not passed as prop
      const nameMap = window.speakerNameMap || {};
      const text = replaceSpeakerNames(results.speaker_annotated_text, nameMap);
      const blob = new Blob([text], { type: 'text/plain' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'speaker_annotated.txt';
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      toast.success('Downloaded as SPEAKER_ANNOTATED.TXT');
      return;
    }
    // Speaker Annotated Text (translated)
    if (format === 'speaker_annotated_translated_txt') {
      const nameMap = window.speakerNameMap || {};
      const text = replaceSpeakerNames(results.speaker_annotated_translated_text, nameMap);
      const blob = new Blob([text], { type: 'text/plain' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'speaker_annotated_translated.txt';
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      toast.success('Downloaded as SPEAKER_ANNOTATED_TRANSLATED.TXT');
      return;
    }

    // Default: use backend
    try {
      const response = await transcribeAPI.downloadResult(format, results);
      const blob = new Blob([response.data], { 
        type: format === 'docx' ? 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' : 'text/plain' 
      });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `transcription.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      toast.success(`Downloaded as ${format.toUpperCase()}`);
    } catch (error) {
      toast.error('Download failed');
      console.error('Download error:', error);
    }
  };

  const handleTranslate = async (targetLang) => {
    if (!results) {
      toast.error('No transcription results to translate');
      return;
    }

    setIsTranslating(true);
    setProgress([]);
    setTranslationResults(null);

    try {
      const response = await transcribeAPI.translateText({
        text: results.plain_text,
        segments: results.segments,
        target_language: targetLang
      });

      if (!response.success) {
        throw new Error(response.error);
      }

      toast.success('Translation started!');
    } catch (error) {
      setIsTranslating(false);
      toast.error(`Translation error: ${error.message}`);
      console.error('Translation error:', error);
    }
  };

  const resetAll = () => {
    startNewSession();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <Toaster position="top-right" />
      
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-4">
              <img 
                src={nationalAssemblyLogo} 
                alt="National Assembly of Pakistan" 
                className="h-16 w-auto"
              />
              <div className="border-l border-gray-300 pl-4">
                <h1 className="text-2xl font-bold text-gray-900">
                  Bilingual Transcription System
                </h1>
                <p className="text-sm text-gray-600">
                  National Assembly of Pakistan
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setShowSystemMonitor(true)}
                className="btn-secondary flex items-center space-x-2"
                title="Monitor system resources and model status"
              >
                <Monitor className="h-4 w-4" />
                <span>System Monitor</span>
              </button>
              
              <button
                onClick={() => setShowSettings(!showSettings)}
                className="btn-secondary flex items-center space-x-2"
              >
                <Settings className="h-4 w-4" />
                <span>Settings</span>
              </button>
              
              <div className="flex items-center space-x-2">
                <div className={`w-2 h-2 rounded-full ${isInitialized ? 'bg-green-500' : 'bg-yellow-500'}`} />
                <span className="text-sm text-gray-600">
                  {isInitialized ? 'Ready' : 'Initializing...'}
                </span>
                {!isInitialized && (
                  <div className="flex items-center space-x-1">
                    <div className="w-3 h-3 border-2 border-primary-500 border-t-transparent rounded-full animate-spin"></div>
                    <button
                      onClick={() => window.location.reload()}
                      className="text-xs text-primary-600 hover:text-primary-800 underline"
                    >
                      Retry
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Panel - File Upload & Controls */}
          <div className="lg:col-span-1 space-y-6">
            {/* Session Management */}
            <div className="card">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-lg font-semibold text-gray-900 flex items-center">
                  <RefreshCw className="h-5 w-5 mr-2" />
                  Session Management
                </h2>
                <button
                  onClick={() => setShowSessionHistory(!showSessionHistory)}
                  className="btn-secondary text-sm px-3 py-1"
                >
                  History
                </button>
              </div>
              
              {/* Session Status Indicator */}
              <div className="mb-4 p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <div className={`w-2 h-2 rounded-full ${
                      currentSessionId ? 'bg-green-500' : 'bg-gray-300'
                    }`} />
                    <span className="text-sm text-gray-600">
                      {currentSessionId ? 'Active Session' : 'No Active Session'}
                    </span>
                  </div>
                  {currentSessionId && (
                    <span className="text-xs text-gray-500 font-mono">
                      {currentSessionId.slice(-8)}
                    </span>
                  )}
                </div>
                {file && (
                  <div className="mt-2 text-xs text-gray-500">
                    File: {file.name}
                  </div>
                )}
                {results && (
                  <div className="mt-1 text-xs text-green-600">
                    ✓ Transcription completed
                  </div>
                )}
                {translationResults && (
                  <div className="mt-1 text-xs text-blue-600">
                    ✓ Translation completed
                  </div>
                )}
              </div>
              
              <div className="space-y-3">
                <button
                  onClick={startNewSession}
                  disabled={isTranscribing || isTranslating}
                  className="w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                >
                  <Plus className="h-4 w-4" />
                  <span>New Transcription Session</span>
                </button>
              </div>
              
              {/* Session History Modal */}
              {showSessionHistory && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-40">
                  <div className="bg-white rounded-lg shadow-lg p-6 w-full max-w-4xl max-h-96 overflow-y-auto">
                    <div className="flex justify-between items-center mb-4">
                      <h3 className="text-lg font-semibold">Session History (Server Storage)</h3>
                      <div className="flex items-center space-x-2">
                        <button
                          onClick={loadSessionsFromServer}
                          className="btn-secondary text-xs px-2 py-1"
                          title="Refresh from server"
                        >
                          <RefreshCw className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => setShowSessionHistory(false)}
                          className="text-gray-400 hover:text-gray-600"
                        >
                          <X className="h-5 w-5" />
                        </button>
                      </div>
                    </div>
                    
                    {sessionHistory.length === 0 ? (
                      <div className="text-center py-8">
                        <p className="text-gray-500 mb-2">No sessions found on server</p>
                        <p className="text-xs text-gray-400">Sessions will be saved automatically when you complete transcriptions</p>
                      </div>
                    ) : (
                      <div className="space-y-3">
                        <div className="text-xs text-gray-500 mb-2">
                          Showing {sessionHistory.length} sessions from server storage
                        </div>
                        {sessionHistory.map((session, index) => (
                          <div key={session.id} className="border rounded-lg p-4 hover:bg-gray-50">
                            <div className="flex justify-between items-start">
                              <div className="flex-1">
                                <div className="flex items-center space-x-2 mb-2">
                                  <p className="font-medium text-sm">{session.fileName}</p>
                                  <span className="text-xs text-gray-500">
                                    {new Date(session.timestamp).toLocaleString()}
                                  </span>
                                </div>
                                
                                <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs text-gray-600 mb-2">
                                  <div>Size: {session.fileSize ? `${(session.fileSize / 1024 / 1024).toFixed(1)}MB` : 'Unknown'}</div>
                                  <div>Duration: {session.duration || 'Unknown'}</div>
                                  <div>Language: {session.language || 'Auto-detected'}</div>
                                  <div>Saved: {session.saved_at ? new Date(session.saved_at).toLocaleString() : 'Unknown'}</div>
                                </div>
                                
                                <div className="flex items-center space-x-2">
                                  {session.hasTranscription && (
                                    <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                                      <CheckCircle className="h-3 w-3 mr-1" />
                                      Transcription
                                    </span>
                                  )}
                                  {session.hasTranslation && (
                                    <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                                      <Languages className="h-3 w-3 mr-1" />
                                      Translation
                                    </span>
                                  )}
                                </div>
                                
                                {session.transcriptionText && (
                                  <div className="mt-2 p-2 bg-gray-50 rounded text-xs">
                                    <p className="text-gray-600 font-medium">Preview:</p>
                                    <p className="text-gray-700">{session.transcriptionText}</p>
                                  </div>
                                )}
                              </div>
                              
                              <div className="flex items-center space-x-2 ml-4">
                                <button
                                  onClick={() => loadSession(session)}
                                  className="btn-secondary text-xs px-2 py-1"
                                >
                                  Load
                                </button>
                                <button
                                  onClick={async () => {
                                    try {
                                      await transcribeAPI.deleteSession(session.id);
                                      await loadSessionsFromServer();
                                      toast.success('Session deleted');
                                    } catch (error) {
                                      toast.error('Failed to delete session');
                                    }
                                  }}
                                  className="btn-secondary text-xs px-2 py-1 text-red-600 hover:text-red-800"
                                  title="Delete session"
                                >
                                  <X className="h-3 w-3" />
                                </button>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* File Upload */}
            <div className="card">
              <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <Upload className="h-5 w-5 mr-2" />
                Upload Media File
              </h2>
              <FileUpload 
                onFileUpload={handleFileUpload}
                file={file}
                disabled={isTranscribing}
              />
            </div>

            {/* Transcription Controls */}
            <div className="card">
              <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <Play className="h-5 w-5 mr-2" />
                Transcription Controls
              </h2>
              
              <div className="space-y-4">
                <button
                  onClick={handleTranscribe}
                  disabled={!file || isTranscribing || !isInitialized}
                  className="w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                  title={!isInitialized ? 'Transcription system is still initializing' : ''}
                >
                  {isTranscribing ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      <span>Transcribing...</span>
                    </>
                  ) : (
                    <>
                      <Mic className="h-4 w-4" />
                      <span>Start Transcription</span>
                    </>
                  )}
                </button>

                <button
                  onClick={resetAll}
                  disabled={isTranscribing}
                  className="w-full btn-secondary disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                >
                  <RotateCcw className="h-4 w-4" />
                  <span>Reset All</span>
                </button>
              </div>
            </div>

            {/* Settings Panel */}
            {showSettings && (
              <div className="card">
                <SettingsPanel
                  settings={settings}
                  onSettingsChange={setSettings}
                />
              </div>
            )}
          </div>

          {/* Right Panel - Progress & Results */}
          <div className="lg:col-span-2 space-y-6">
            {/* Progress Indicator */}
            {isTranscribing && (
              <div className="card">
                <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                  Transcription Progress
                </h2>
                <ProgressIndicator progress={progress} />
              </div>
            )}

            {/* Results */}
            {results && (
              <div className="space-y-6">
                {/* Analytics Dashboard */}
                <div className="card">
                  <AnalyticsDashboard 
                    analytics={results.analytics}
                    speakerSegments={results.speaker_segments}
                    metadata={results.metadata}
                  />
                </div>

                {/* Export Options */}
                <div className="card">
                  <ExportOptions 
                    results={results}
                    onDownload={handleDownload}
                  />
                </div>

                {/* Transcription Results */}
                <div className="card">
                  <div className="flex justify-between items-center mb-4">
                    <h2 className="text-lg font-semibold text-gray-900 flex items-center">
                      <FileText className="h-5 w-5 mr-2" />
                      Transcription Results
                    </h2>
                  </div>
                  
                  <TranscriptionResults 
                    results={results}
                    onTranslate={handleTranslate}
                  />
                </div>
              </div>
            )}

            {/* Translation Section */}
            {results && !translationResults && (
              <div className="card">
                <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                  <Languages className="h-5 w-5 mr-2" />
                  Translation
                </h2>
                
                <div className="space-y-4">
                  <p className="text-sm text-gray-600">
                    Translate the transcribed text to another language:
                  </p>
                  
                  <div className="flex space-x-2">
                    <button
                      onClick={() => handleTranslate('en')}
                      disabled={isTranslating}
                      className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
                    >
                      {isTranslating ? (
                        <>
                          <Loader2 className="h-4 w-4 animate-spin" />
                          <span>Translating...</span>
                        </>
                      ) : (
                        <>
                          <Languages className="h-4 w-4" />
                          <span>Translate to English</span>
                        </>
                      )}
                    </button>
                    
                    <button
                      onClick={() => handleTranslate('ur')}
                      disabled={isTranslating}
                      className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
                    >
                      {isTranslating ? (
                        <>
                          <Loader2 className="h-4 w-4 animate-spin" />
                          <span>Translating...</span>
                        </>
                      ) : (
                        <>
                          <Languages className="h-4 w-4" />
                          <span>Translate to Urdu</span>
                        </>
                      )}
                    </button>
                  </div>
                </div>
              </div>
            )}

            {/* Translation Progress */}
            {isTranslating && (
              <div className="card">
                <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                  Translation Progress
                </h2>
                <ProgressIndicator progress={progress} />
              </div>
            )}

            {/* Translation Results */}
            {translationResults && (
              <div className="card">
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-lg font-semibold text-gray-900 flex items-center">
                    <Languages className="h-5 w-5 mr-2" />
                    Translation Results
                  </h2>
                  
                  <div className="flex space-x-2">
                    <button
                      onClick={() => handleDownload('txt')}
                      className="btn-secondary flex items-center space-x-1 text-sm"
                    >
                      <Download className="h-4 w-4" />
                      <span>TXT</span>
                    </button>
                    <button
                      onClick={() => handleDownload('srt')}
                      className="btn-secondary flex items-center space-x-1 text-sm"
                    >
                      <Download className="h-4 w-4" />
                      <span>SRT</span>
                    </button>
                  </div>
                </div>
                
                <TranscriptionResults 
                  results={translationResults}
                  onTranslate={handleTranslate}
                  isTranslationResults={true}
                />
              </div>
            )}

                         {/* Welcome Message */}
             {!file && !results && !isTranscribing && (
               <div className="card text-center py-12">
                 <div className="max-w-md mx-auto">
                   <div className="bg-primary-100 p-4 rounded-full w-16 h-16 mx-auto mb-4 flex items-center justify-center">
                     <img 
                       src={nationalAssemblyLogo} 
                       alt="National Assembly" 
                       className="h-8 w-auto"
                     />
                   </div>
                   <h3 className="text-xl font-semibold text-gray-900 mb-2">
                     Welcome to Bilingual Transcription System
                   </h3>
                   <p className="text-gray-600 mb-6">
                     Upload an audio or video file to get started with transcription. 
                     After transcription, you can translate the text to your preferred language.
                   </p>
                   <div className="flex justify-center space-x-4 text-sm text-gray-500">
                     <div className="flex items-center">
                       <CheckCircle className="h-4 w-4 mr-1" />
                       <span>Urdu & English</span>
                     </div>
                     <div className="flex items-center">
                       <CheckCircle className="h-4 w-4 mr-1" />
                       <span>Separate Translation</span>
                     </div>
                     <div className="flex items-center">
                       <CheckCircle className="h-4 w-4 mr-1" />
                       <span>Multiple Formats</span>
                     </div>
                   </div>
                 </div>
               </div>
             )}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
            <div className="flex items-center space-x-3">
              <img 
                src={nationalAssemblyLogo} 
                alt="National Assembly of Pakistan" 
                className="h-8 w-auto"
              />
              <div>
                <p className="text-sm font-medium text-gray-900">
                  National Assembly of Pakistan
                </p>
                <p className="text-xs text-gray-600">
                  Official Bilingual Transcription System
                </p>
              </div>
            </div>
            <div className="flex items-center space-x-6 text-sm text-gray-600">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <span>System Status: Operational</span>
              </div>
              <button
                className="text-primary-600 hover:underline font-semibold"
                onClick={() => setAboutOpen(true)}
              >
                About / Credits
              </button>
              <div className="hidden md:block">
                <span>© 2025
                   National Assembly of Pakistan. All rights reserved.</span>
              </div>
            </div>
          </div>
        </div>
      </footer>
      <AboutModal open={aboutOpen} onClose={() => setAboutOpen(false)} />
      <SystemMonitor 
        isVisible={showSystemMonitor} 
        onClose={() => setShowSystemMonitor(false)} 
      />
    </div>
  );
}

export default App;
