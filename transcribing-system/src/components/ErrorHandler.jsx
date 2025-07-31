import React from 'react';
import { AlertCircle, RefreshCw, Info } from 'lucide-react';

const ErrorHandler = ({ error, onRetry, onDismiss }) => {
  const getErrorType = (error) => {
    if (!error) return 'unknown';
    
    const message = error.message?.toLowerCase() || '';
    
    if (message.includes('timeout') || error.isTimeout) {
      return 'timeout';
    }
    if (message.includes('disk') || message.includes('space')) {
      return 'disk_space';
    }
    if (message.includes('memory') || message.includes('ram')) {
      return 'memory';
    }
    if (message.includes('network') || message.includes('connection')) {
      return 'network';
    }
    if (message.includes('model') || message.includes('whisper')) {
      return 'model_loading';
    }
    
    return 'unknown';
  };

  const getErrorTitle = (errorType) => {
    switch (errorType) {
      case 'timeout':
        return 'Request Timed Out';
      case 'disk_space':
        return 'Insufficient Disk Space';
      case 'memory':
        return 'Low Memory Warning';
      case 'network':
        return 'Network Connection Error';
      case 'model_loading':
        return 'Model Loading Error';
      default:
        return 'An Error Occurred';
    }
  };

  const getErrorDescription = (errorType) => {
    switch (errorType) {
      case 'timeout':
        return 'The operation took too long to complete. This often happens when loading large models for the first time.';
      case 'disk_space':
        return 'Your system is running low on disk space. Models require several gigabytes of storage.';
      case 'memory':
        return 'Your system is running low on memory. Try closing other applications to free up RAM.';
      case 'network':
        return 'There was a problem connecting to the transcription service. Please check your internet connection.';
      case 'model_loading':
        return 'There was an error loading the transcription model. This may be due to insufficient resources.';
      default:
        return 'An unexpected error occurred. Please try again or contact support if the problem persists.';
    }
  };

  const getErrorSuggestions = (errorType) => {
    switch (errorType) {
      case 'timeout':
        return [
          'Wait a few minutes and try again',
          'Try using a smaller model size in settings',
          'Check your internet connection',
          'Restart the application'
        ];
      case 'disk_space':
        return [
          'Free up disk space by deleting unnecessary files',
          'Clear temporary files and downloads',
          'Move large files to external storage',
          'Try using a smaller model size'
        ];
      case 'memory':
        return [
          'Close other applications to free memory',
          'Restart your computer',
          'Try using a smaller model size',
          'Check for memory-intensive processes'
        ];
      case 'network':
        return [
          'Check your internet connection',
          'Try refreshing the page',
          'Check if the backend server is running',
          'Try again in a few minutes'
        ];
      case 'model_loading':
        return [
          'Try using a smaller model size',
          'Restart the application',
          'Check available disk space and memory',
          'Wait a few minutes and try again'
        ];
      default:
        return [
          'Try refreshing the page',
          'Restart the application',
          'Check system resources',
          'Contact support if the problem persists'
        ];
    }
  };

  const errorType = getErrorType(error);

  return (
    <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
      <div className="flex items-start space-x-3">
        <AlertCircle className="h-5 w-5 text-red-600 mt-0.5 flex-shrink-0" />
        <div className="flex-1">
          <h3 className="text-sm font-medium text-red-800 mb-1">
            {getErrorTitle(errorType)}
          </h3>
          <p className="text-sm text-red-700 mb-3">
            {getErrorDescription(errorType)}
          </p>
          
          <div className="bg-red-100 rounded-md p-3 mb-3">
            <div className="flex items-start space-x-2">
              <Info className="h-4 w-4 text-red-600 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-xs font-medium text-red-800 mb-2">Suggestions:</p>
                <ul className="text-xs text-red-700 space-y-1">
                  {getErrorSuggestions(errorType).map((suggestion, index) => (
                    <li key={index} className="flex items-start space-x-1">
                      <span className="text-red-600">•</span>
                      <span>{suggestion}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
          
          <div className="flex space-x-2">
            {onRetry && (
              <button
                onClick={onRetry}
                className="inline-flex items-center space-x-1 px-3 py-1.5 text-xs font-medium text-red-700 bg-red-100 border border-red-300 rounded hover:bg-red-200 focus:outline-none focus:ring-2 focus:ring-red-500"
              >
                <RefreshCw className="h-3 w-3" />
                <span>Retry</span>
              </button>
            )}
            {onDismiss && (
              <button
                onClick={onDismiss}
                className="inline-flex items-center px-3 py-1.5 text-xs font-medium text-gray-600 bg-gray-100 border border-gray-300 rounded hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-gray-500"
              >
                Dismiss
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ErrorHandler; 