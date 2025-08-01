import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileAudio, FileVideo, X, CheckCircle } from 'lucide-react';

const FileUpload = ({ onFileUpload, file, disabled }) => {
  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      onFileUpload(acceptedFiles[0]);
    }
  }, [onFileUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'audio/*': ['.mp3', '.wav', '.m4a', '.aac', '.ogg'],
      'video/*': ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.webm']
    },
    maxFiles: 1,
    disabled: disabled
  });

  const getFileIcon = (file) => {
    if (file.type.startsWith('audio/')) {
      return <FileAudio className="h-8 w-8 text-blue-500" />;
    } else if (file.type.startsWith('video/')) {
      return <FileVideo className="h-8 w-8 text-purple-500" />;
    }
    return <Upload className="h-8 w-8 text-gray-500" />;
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const removeFile = () => {
    onFileUpload(null);
  };

  if (file) {
    return (
      <div className="border-2 border-dashed border-green-300 bg-green-50 rounded-lg p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            {getFileIcon(file)}
            <div>
              <p className="text-sm font-medium text-gray-900">{file.name}</p>
              <p className="text-xs text-gray-500">{formatFileSize(file.size)}</p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <CheckCircle className="h-5 w-5 text-green-500" />
            <button
              onClick={removeFile}
              disabled={disabled}
              className="text-gray-400 hover:text-gray-600 disabled:opacity-50"
              title="Remove file and clear session"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>
        <div className="mt-2 text-xs text-gray-600">
          <p>✓ File ready for transcription</p>
          <p>💡 Tip: Use "New Transcription Session" to start fresh</p>
        </div>
      </div>
    );
  }

  return (
    <div
      {...getRootProps()}
      className={`
        border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors
        ${isDragActive 
          ? 'border-primary-400 bg-primary-50' 
          : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
        }
        ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
      `}
    >
      <input {...getInputProps()} />
      <Upload className="h-12 w-12 mx-auto mb-4 text-gray-400" />
      <p className="text-sm text-gray-600 mb-2">
        {isDragActive
          ? 'Drop the file here...'
          : 'Drag & drop an audio or video file here, or click to select'
        }
      </p>
      <p className="text-xs text-gray-500">
        Supports: MP3, WAV, M4A, MP4, AVI, MOV, MKV, FLV, WEBM (Max 500MB)
      </p>
    </div>
  );
};

export default FileUpload; 