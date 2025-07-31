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
  Monitor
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
            } else if (isTranslating) {
              setIsTranslating(false);
              setTranslationResults(completeMessage.result);
              toast.success('Translation completed!');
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

  const handleFileUpload = useCallback((uploadedFile) => {
    setFile(uploadedFile);
    setResults(null);
    setProgress([]);
  }, []);

  const handleTranscribe = async () => {
    if (!file) {
      toast.error('Please select a file first');
      return;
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
    setFile(null);
    setResults(null);
    setTranslationResults(null);
    setProgress([]);
    setIsTranscribing(false);
    setIsTranslating(false);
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
