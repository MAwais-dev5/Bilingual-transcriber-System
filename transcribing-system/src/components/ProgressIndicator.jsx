import { useEffect, useRef } from 'react';
import { Loader2, CheckCircle, AlertCircle, Clock } from 'lucide-react';

const ProgressIndicator = ({ progress }) => {
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [progress]);

  const getMessageIcon = (message) => {
    if (message.type === 'error') {
      return <AlertCircle className="h-4 w-4 text-red-500" />;
    } else if (message.type === 'complete') {
      return <CheckCircle className="h-4 w-4 text-green-500" />;
    } else if (message.message?.includes('Installing')) {
      return <Loader2 className="h-4 w-4 text-blue-500 animate-spin" />;
    } else if (message.message?.includes('Processing')) {
      return <Loader2 className="h-4 w-4 text-purple-500 animate-spin" />;
    } else if (message.message?.includes('Transcribing')) {
      return <Loader2 className="h-4 w-4 text-orange-500 animate-spin" />;
    } else if (message.message?.includes('Translating')) {
      return <Loader2 className="h-4 w-4 text-indigo-500 animate-spin" />;
    }
    return <Clock className="h-4 w-4 text-gray-500" />;
  };

  const getMessageColor = (message) => {
    if (message.type === 'error') {
      return 'text-red-700 bg-red-50 border-red-200';
    } else if (message.type === 'complete') {
      return 'text-green-700 bg-green-50 border-green-200';
    } else if (message.message?.includes('✅')) {
      return 'text-green-700 bg-green-50 border-green-200';
    } else if (message.message?.includes('❌')) {
      return 'text-red-700 bg-red-50 border-red-200';
    }
    return 'text-gray-700 bg-gray-50 border-gray-200';
  };

  const formatMessage = (message) => {
    let text = message.message || message.error || 'Processing...';
    
    // Remove emoji prefixes for cleaner display
    text = text.replace(/^[✅❌🔧📦🎵🎬🔊📝🌐💾]/g, '').trim();
    
    // Add back some context
    if (message.message?.includes('Installing')) {
      text = `Installing: ${text}`;
    } else if (message.message?.includes('Processing')) {
      text = `Processing: ${text}`;
    } else if (message.message?.includes('Transcribing')) {
      text = `Transcribing: ${text}`;
    } else if (message.message?.includes('Translating')) {
      text = `Translating: ${text}`;
    }
    
    return text;
  };

  if (progress.length === 0) {
    return (
      <div className="text-center py-8">
        <Loader2 className="h-8 w-8 mx-auto text-primary-500 animate-spin mb-4" />
        <p className="text-gray-600">Initializing transcription...</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <div className="bg-gray-100 rounded-lg p-4 max-h-64 overflow-y-auto">
        {progress.map((message, index) => (
          <div
            key={index}
            className={`flex items-start space-x-3 p-3 rounded-lg border ${getMessageColor(message)} mb-2`}
          >
            {getMessageIcon(message)}
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium">
                {formatMessage(message)}
              </p>
              {message.type === 'error' && (
                <p className="text-xs text-red-600 mt-1">
                  {message.error}
                </p>
              )}
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>
      
      <div className="flex items-center justify-between text-sm text-gray-600">
        <span>
          {progress.length} message{progress.length !== 1 ? 's' : ''}
        </span>
        <span>
          {progress.some(msg => msg.type === 'complete') ? 'Completed' : 'In Progress'}
        </span>
      </div>
    </div>
  );
};

export default ProgressIndicator; 