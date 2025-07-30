import { useState } from 'react';
import { Languages, Copy, CheckCircle, Clock, User, FileText } from 'lucide-react';
import { toast } from 'react-hot-toast';

const TranscriptionResults = ({ results, onTranslate, isTranslationResults = false }) => {
  const [activeTab, setActiveTab] = useState('plain');
  const [copied, setCopied] = useState(false);

  const copyToClipboard = async (text) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      toast.success('Copied to clipboard!');
      setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      toast.error('Failed to copy to clipboard');
    }
  };

  const detectLanguage = (text) => {
    // Simple language detection based on character sets
    const urduPattern = /[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/;
    const englishPattern = /[a-zA-Z]/;
    
    if (urduPattern.test(text)) {
      return 'urdu';
    } else if (englishPattern.test(text)) {
      return 'english';
    }
    return 'mixed';
  };

  const formatText = (text) => {
    if (!text) return '';
    
    const language = detectLanguage(text);
    const className = language === 'urdu' ? 'font-nastaliq text-lg' : 'font-calibri';
    
    return (
      <span className={className}>
        {text}
      </span>
    );
  };

  const formatTimestamp = (seconds) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);
    
    if (hours > 0) {
      return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

  const renderPlainText = () => (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h4 className="text-sm font-medium text-gray-700">Plain Text</h4>
        <button
          onClick={() => copyToClipboard(results.plain_text)}
          className="btn-secondary flex items-center space-x-1 text-sm"
        >
          {copied ? <CheckCircle className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
          <span>{copied ? 'Copied!' : 'Copy'}</span>
        </button>
      </div>
      <div className="bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
        <div className="whitespace-pre-wrap leading-relaxed">
          {formatText(results.plain_text)}
        </div>
      </div>
    </div>
  );

  const renderTimestamped = () => (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h4 className="text-sm font-medium text-gray-700">
          {isTranslationResults ? 'Translated Timestamped Text' : 'Timestamped Text'}
        </h4>
        <button
          onClick={() => copyToClipboard(isTranslationResults ? results.timestamped_translated_text : results.timestamped_text)}
          className="btn-secondary flex items-center space-x-1 text-sm"
        >
          {copied ? <CheckCircle className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
          <span>{copied ? 'Copied!' : 'Copy'}</span>
        </button>
      </div>
      <div className="bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
        <div className="space-y-2">
          {results.segments?.map((segment, index) => (
            <div key={index} className="flex items-start space-x-3 p-2 rounded bg-white">
              <div className="flex-shrink-0">
                <span className="text-xs text-gray-500 font-mono">
                  {formatTimestamp(segment.start)}
                </span>
              </div>
              <div className="flex-1">
                {formatText(segment.text)}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  const renderSubtitles = () => (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h4 className="text-sm font-medium text-gray-700">
          {isTranslationResults ? 'Bilingual SRT Subtitles' : 'SRT Subtitles'}
        </h4>
        <button
          onClick={() => copyToClipboard(results.srt_subtitles)}
          className="btn-secondary flex items-center space-x-1 text-sm"
        >
          {copied ? <CheckCircle className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
          <span>{copied ? 'Copied!' : 'Copy'}</span>
        </button>
      </div>
      <div className="bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
        <pre className="text-sm font-mono whitespace-pre-wrap">
          {results.srt_subtitles}
        </pre>
      </div>
    </div>
  );

  const renderTranslated = () => (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h4 className="text-sm font-medium text-gray-700">Translated Text</h4>
        <button
          onClick={() => copyToClipboard(results.translated_text)}
          className="btn-secondary flex items-center space-x-1 text-sm"
        >
          {copied ? <CheckCircle className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
          <span>{copied ? 'Copied!' : 'Copy'}</span>
        </button>
      </div>
      <div className="bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
        <div className="whitespace-pre-wrap leading-relaxed">
          {formatText(results.translated_text)}
        </div>
      </div>
    </div>
  );

  const renderBilingual = () => {
    return (
      <div className="space-y-4">
        <div className="flex justify-between items-center">
          <h4 className="text-sm font-medium text-gray-700">Bilingual Text</h4>
          <button
            onClick={() => copyToClipboard(results.bilingual_text)}
            className="btn-secondary flex items-center space-x-1 text-sm"
          >
            {copied ? <CheckCircle className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
            <span>{copied ? 'Copied!' : 'Copy'}</span>
          </button>
        </div>
        <div className="bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
          <div className="space-y-3">
            {results.bilingual_segments?.map((segment, index) => (
            <div key={index} className="p-3 rounded bg-white border-l-4 border-primary-500">
              <div className="flex items-start space-x-3">
                <div className="flex-shrink-0">
                  <span className="text-xs text-gray-500 font-mono">
                    {formatTimestamp(segment.start)}
                  </span>
                </div>
                <div className="flex-1 space-y-2">
                  <div className="font-nastaliq text-lg">
                    {segment.original}
                  </div>
                  <div className="font-calibri text-sm text-gray-600 border-t pt-2">
                    {segment.translated}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
    );
  };

  const renderSpeakerAnnotated = () => (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h4 className="text-sm font-medium text-gray-700">Speaker Annotated Transcription</h4>
        <button
          onClick={() => copyToClipboard(results.speaker_annotated_text)}
          className="btn-secondary flex items-center space-x-1 text-sm"
        >
          {copied ? <CheckCircle className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
          <span>{copied ? 'Copied!' : 'Copy'}</span>
        </button>
      </div>
      <div className="bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
        <pre className="whitespace-pre-wrap leading-relaxed font-nastaliq text-lg">
          {results.speaker_annotated_text}
        </pre>
      </div>
    </div>
  );

  const tabs = [
    { id: 'plain', label: 'Plain Text', icon: FileText },
    { id: 'timestamped', label: 'Timestamped', icon: Clock },
    { id: 'subtitles', label: 'Subtitles', icon: Languages },
  ];

  // Remove plain text tab for translation results
  if (isTranslationResults) {
    tabs.shift(); // Remove the first tab (plain text)
    // Set default active tab to translated if plain text was active
    if (activeTab === 'plain') {
      setActiveTab('translated');
    }
  }

  // Add translation tabs if available
  if (results.translated_text) {
    if (isTranslationResults) {
      // For translation results, add translated tab at the beginning
      tabs.unshift({ id: 'translated', label: 'Translated', icon: Languages });
    } else {
      // For transcription results, add at the end
      tabs.push({ id: 'translated', label: 'Translated', icon: Languages });
    }
  }
  if (results.bilingual_text) {
    tabs.push({ id: 'bilingual', label: 'Bilingual', icon: Languages });
  }
  if (results.speaker_annotated_text) {
    tabs.push({ id: 'speaker_annotated', label: 'Speaker Annotated', icon: User });
  }

  // Add Speaker Annotated tab for translation results if available
  if (isTranslationResults && results.speaker_annotated_translated_text) {
    tabs.push({ id: 'speaker_annotated', label: 'Speaker Annotated', icon: User });
  }

  const renderSpeakerAnnotatedTranslated = () => (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h4 className="text-sm font-medium text-gray-700">Speaker Annotated Transcription (Translated)</h4>
        <button
          onClick={() => copyToClipboard(results.speaker_annotated_translated_text)}
          className="btn-secondary flex items-center space-x-1 text-sm"
        >
          {copied ? <CheckCircle className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
          <span>{copied ? 'Copied!' : 'Copy'}</span>
        </button>
      </div>
      <div className="bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
        <pre className="whitespace-pre-wrap leading-relaxed font-nastaliq text-lg">
          {results.speaker_annotated_translated_text}
        </pre>
      </div>
    </div>
  );

  return (
    <div className="space-y-4">
      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`
                  py-2 px-1 border-b-2 font-medium text-sm flex items-center space-x-1
                  ${activeTab === tab.id
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }
                `}
              >
                <Icon className="h-4 w-4" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="mt-4">
        {activeTab === 'plain' && !isTranslationResults && renderPlainText()}
        {activeTab === 'timestamped' && renderTimestamped()}
        {activeTab === 'subtitles' && renderSubtitles()}
        {activeTab === 'translated' && renderTranslated()}
        {activeTab === 'bilingual' && renderBilingual()}
        {activeTab === 'speaker_annotated' &&
          (isTranslationResults
            ? renderSpeakerAnnotatedTranslated()
            : renderSpeakerAnnotated())}
      </div>

      {/* Metadata */}
      {results.metadata && (
        <div className="mt-6 p-4 bg-gray-50 rounded-lg">
          <h4 className="text-sm font-medium text-gray-700 mb-3">Transcription Details</h4>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
            <div>
              <span className="text-gray-500">Duration:</span>
              <p className="font-medium">{results.metadata.duration || 'N/A'}</p>
            </div>
            <div>
              <span className="text-gray-500">Language:</span>
              <p className="font-medium">{results.metadata.detected_language || 'Auto-detected'}</p>
            </div>
            <div>
              <span className="text-gray-500">Words:</span>
              <p className="font-medium">{results.metadata.total_words || 'N/A'}</p>
            </div>
            <div>
              <span className="text-gray-500">Segments:</span>
              <p className="font-medium">{results.segments?.length || 0}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default TranscriptionResults; 