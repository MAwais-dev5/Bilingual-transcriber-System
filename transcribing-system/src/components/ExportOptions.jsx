import React, { useState } from 'react';
import { 
  Download, 
  FileText, 
  Code, 
  FileSpreadsheet, 
  FileVideo,
  Users,
  BarChart3
} from 'lucide-react';

const ExportOptions = ({ results, onDownload }) => {
  const [selectedFormat, setSelectedFormat] = useState('txt');

  const exportFormats = [
    {
      id: 'txt',
      name: 'Plain Text',
      description: 'Simple text format',
      icon: FileText,
      color: 'text-blue-600',
      bgColor: 'bg-blue-50',
      borderColor: 'border-blue-200'
    },
    {
      id: 'srt',
      name: 'SRT Subtitles',
      description: 'Standard subtitle format',
      icon: FileVideo,
      color: 'text-green-600',
      bgColor: 'bg-green-50',
      borderColor: 'border-green-200'
    },
    {
      id: 'json',
      name: 'JSON',
      description: 'Structured data with metadata',
      icon: Code,
      color: 'text-purple-600',
      bgColor: 'bg-purple-50',
      borderColor: 'border-purple-200'
    },
    {
      id: 'xml',
      name: 'XML',
      description: 'Structured markup format',
      icon: Code,
      color: 'text-orange-600',
      bgColor: 'bg-orange-50',
      borderColor: 'border-orange-200'
    },
    {
      id: 'vtt',
      name: 'WebVTT',
      description: 'Web video text tracks',
      icon: FileVideo,
      color: 'text-indigo-600',
      bgColor: 'bg-indigo-50',
      borderColor: 'border-indigo-200'
    },
    {
      id: 'csv',
      name: 'CSV',
      description: 'Spreadsheet format with timestamps',
      icon: FileSpreadsheet,
      color: 'text-emerald-600',
      bgColor: 'bg-emerald-50',
      borderColor: 'border-emerald-200'
    },
    {
      id: 'md',
      name: 'Markdown',
      description: 'Formatted documentation',
      icon: FileText,
      color: 'text-gray-600',
      bgColor: 'bg-gray-50',
      borderColor: 'border-gray-200'
    },
    {
      id: 'stl',
      name: 'EBU-STL',
      description: 'Professional broadcast standard',
      icon: FileVideo,
      color: 'text-red-600',
      bgColor: 'bg-red-50',
      borderColor: 'border-red-200'
    }
  ];

  const speakerFormats = [
    {
      id: 'speaker_txt',
      name: 'Speaker Annotated Text',
      description: 'Text with speaker labels',
      icon: Users,
      color: 'text-cyan-600',
      bgColor: 'bg-cyan-50',
      borderColor: 'border-cyan-200'
    },
    {
      id: 'speaker_srt',
      name: 'Speaker Annotated SRT',
      description: 'SRT with speaker labels',
      icon: Users,
      color: 'text-teal-600',
      bgColor: 'bg-teal-50',
      borderColor: 'border-teal-200'
    }
  ];

  const handleDownload = () => {
    if (onDownload && selectedFormat) {
      onDownload(selectedFormat);
    }
  };

  const hasSpeakerData = results?.speaker_segments && results.speaker_segments.length > 0;

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
        <Download className="w-5 h-5 mr-2" />
        Export Options
      </h3>

      {/* Standard Formats */}
      <div className="mb-6">
        <h4 className="text-md font-semibold text-gray-700 mb-3">Standard Formats</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
          {exportFormats.map((format) => {
            const Icon = format.icon;
            return (
              <div
                key={format.id}
                className={`p-3 rounded-lg border-2 cursor-pointer transition-all ${
                  selectedFormat === format.id
                    ? `${format.bgColor} ${format.borderColor} border-2`
                    : 'bg-white border-gray-200 hover:border-gray-300'
                }`}
                onClick={() => setSelectedFormat(format.id)}
              >
                <div className="flex items-center mb-2">
                  <Icon className={`w-4 h-4 mr-2 ${format.color}`} />
                  <span className="text-sm font-medium text-gray-800">
                    {format.name}
                  </span>
                </div>
                <p className="text-xs text-gray-600">{format.description}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Speaker Formats (only show if speaker data is available) */}
      {hasSpeakerData && (
        <div className="mb-6">
          <h4 className="text-md font-semibold text-gray-700 mb-3 flex items-center">
            <Users className="w-4 h-4 mr-2" />
            Speaker Annotated Formats
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {speakerFormats.map((format) => {
              const Icon = format.icon;
              return (
                <div
                  key={format.id}
                  className={`p-3 rounded-lg border-2 cursor-pointer transition-all ${
                    selectedFormat === format.id
                      ? `${format.bgColor} ${format.borderColor} border-2`
                      : 'bg-white border-gray-200 hover:border-gray-300'
                  }`}
                  onClick={() => setSelectedFormat(format.id)}
                >
                  <div className="flex items-center mb-2">
                    <Icon className={`w-4 h-4 mr-2 ${format.color}`} />
                    <span className="text-sm font-medium text-gray-800">
                      {format.name}
                    </span>
                  </div>
                  <p className="text-xs text-gray-600">{format.description}</p>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Analytics Export */}
      {results?.analytics && (
        <div className="mb-6">
          <h4 className="text-md font-semibold text-gray-700 mb-3 flex items-center">
            <BarChart3 className="w-4 h-4 mr-2" />
            Analytics Export
          </h4>
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
            <p className="text-sm text-yellow-800">
              Analytics data is included in JSON and Markdown exports. 
              Speaker statistics are available in speaker-annotated formats.
            </p>
          </div>
        </div>
      )}

      {/* Download Button */}
      <div className="flex justify-center">
        <button
          onClick={handleDownload}
          disabled={!selectedFormat}
          className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white px-6 py-2 rounded-lg flex items-center transition-colors"
        >
          <Download className="w-4 h-4 mr-2" />
          Download {selectedFormat.toUpperCase()}
        </button>
      </div>

      {/* Format Information */}
      <div className="mt-4 p-3 bg-gray-50 rounded-lg">
        <h5 className="text-sm font-medium text-gray-700 mb-2">Format Information</h5>
        <div className="text-xs text-gray-600 space-y-1">
          <p><strong>JSON:</strong> Complete data with metadata, analytics, and speaker information</p>
          <p><strong>XML:</strong> Structured markup with timestamps and speaker data</p>
          <p><strong>CSV:</strong> Spreadsheet-friendly format with timestamps and word counts</p>
          <p><strong>WebVTT:</strong> Web-compatible subtitle format</p>
          <p><strong>EBU-STL:</strong> Professional broadcast industry standard</p>
          <p><strong>Markdown:</strong> Formatted documentation with analytics</p>
        </div>
      </div>
    </div>
  );
};

export default ExportOptions; 