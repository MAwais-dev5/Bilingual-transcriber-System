import React from 'react';
import { 
  BarChart3, 
  Users, 
  Clock, 
  FileText, 
  TrendingUp, 
  Activity,
  PieChart,
  Target
} from 'lucide-react';

const AnalyticsDashboard = ({ analytics, speakerSegments, metadata }) => {
  // Debug logging
  console.log('Analytics Dashboard Props:', { analytics, speakerSegments, metadata });
  
  if (!analytics) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
          <BarChart3 className="w-5 h-5 mr-2" />
          Analytics Dashboard
        </h3>
        {metadata ? (
          <div className="space-y-4">
            <p className="text-gray-500">Limited analytics data available</p>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-blue-50 rounded-lg p-4">
                <div className="flex items-center">
                  <Clock className="w-8 h-8 text-blue-600" />
                  <div className="ml-3">
                    <p className="text-sm font-medium text-blue-600">Duration</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {metadata.duration || 'N/A'}
                    </p>
                  </div>
                </div>
              </div>
              <div className="bg-green-50 rounded-lg p-4">
                <div className="flex items-center">
                  <FileText className="w-8 h-8 text-green-600" />
                  <div className="ml-3">
                    <p className="text-sm font-medium text-green-600">Model Used</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {metadata.model_used || 'N/A'}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ) : (
          <p className="text-gray-500">No analytics data available</p>
        )}
      </div>
    );
  }

  const { basic_stats, language_stats, speaker_stats, quality_metrics } = analytics;
  
  // Debug logging for basic stats
  console.log('Basic Stats:', basic_stats);

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-6 flex items-center">
        <BarChart3 className="w-5 h-5 mr-2" />
        Analytics Dashboard
      </h3>

      {/* Basic Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <div className="bg-blue-50 rounded-lg p-4">
          <div className="flex items-center">
            <Clock className="w-8 h-8 text-blue-600" />
            <div className="ml-3">
              <p className="text-sm font-medium text-blue-600">Duration</p>
              <p className="text-lg font-semibold text-gray-900">
                {basic_stats?.total_duration_formatted || '0:00'}
              </p>
              <p className="text-xs text-gray-500">
                Raw: {basic_stats?.total_duration_seconds || 0}s
              </p>
            </div>
          </div>
        </div>

        <div className="bg-green-50 rounded-lg p-4">
          <div className="flex items-center">
            <FileText className="w-8 h-8 text-green-600" />
            <div className="ml-3">
              <p className="text-sm font-medium text-green-600">Words</p>
              <p className="text-lg font-semibold text-gray-900">
                {basic_stats?.total_words || 0}
              </p>
              <p className="text-xs text-gray-500">
                Segments: {basic_stats?.total_segments || 0}
              </p>
            </div>
          </div>
        </div>

        <div className="bg-purple-50 rounded-lg p-4">
          <div className="flex items-center">
            <Activity className="w-8 h-8 text-purple-600" />
            <div className="ml-3">
              <p className="text-sm font-medium text-purple-600">WPM</p>
              <p className="text-lg font-semibold text-gray-900">
                {basic_stats?.words_per_minute?.toFixed(1) || 0}
              </p>
            </div>
          </div>
        </div>

        <div className="bg-orange-50 rounded-lg p-4">
          <div className="flex items-center">
            <Target className="w-8 h-8 text-orange-600" />
            <div className="ml-3">
              <p className="text-sm font-medium text-orange-600">Segments</p>
              <p className="text-lg font-semibold text-gray-900">
                {basic_stats?.total_segments || 0}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Language Distribution */}
      {language_stats && (
        <div className="mb-6">
          <h4 className="text-md font-semibold text-gray-700 mb-3 flex items-center">
            <PieChart className="w-4 h-4 mr-2" />
            Language Distribution
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-blue-100 rounded-lg p-3">
              <p className="text-sm text-blue-700">Urdu Segments</p>
              <p className="text-lg font-semibold text-blue-900">
                {language_stats.urdu_segments || 0}
              </p>
            </div>
            <div className="bg-green-100 rounded-lg p-3">
              <p className="text-sm text-green-700">English Segments</p>
              <p className="text-lg font-semibold text-green-900">
                {language_stats.english_segments || 0}
              </p>
            </div>
            <div className="bg-purple-100 rounded-lg p-3">
              <p className="text-sm text-purple-700">Mixed Segments</p>
              <p className="text-lg font-semibold text-purple-900">
                {language_stats.mixed_segments || 0}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Speaker Statistics */}
      {speaker_stats && Object.keys(speaker_stats).length > 0 && (
        <div className="mb-6">
          <h4 className="text-md font-semibold text-gray-700 mb-3 flex items-center">
            <Users className="w-4 h-4 mr-2" />
            Speaker Analysis
          </h4>
          <div className="space-y-3">
            {Object.entries(speaker_stats).map(([speaker, stats]) => (
              <div key={speaker} className="bg-gray-50 rounded-lg p-4">
                <div className="flex justify-between items-center mb-2">
                  <h5 className="font-medium text-gray-800">{speaker}</h5>
                  <span className="text-sm text-gray-500">
                    {stats.segments} segments
                  </span>
                </div>
                <div className="grid grid-cols-3 gap-4 text-sm">
                  <div>
                    <p className="text-gray-600">Speaking Time</p>
                    <p className="font-semibold text-gray-900">
                      {formatDuration(stats.total_time)}
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-600">Words</p>
                    <p className="font-semibold text-gray-900">
                      {stats.total_words}
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-600">WPM</p>
                    <p className="font-semibold text-gray-900">
                      {stats.words_per_minute?.toFixed(1) || 0}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Quality Metrics */}
      {quality_metrics && (
        <div className="mb-6">
          <h4 className="text-md font-semibold text-gray-700 mb-3 flex items-center">
            <TrendingUp className="w-4 h-4 mr-2" />
            Quality Metrics
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-green-100 rounded-lg p-3">
              <p className="text-sm text-green-700">Confidence Score</p>
              <p className="text-lg font-semibold text-green-900">
                {quality_metrics.confidence_percentage?.toFixed(1) || 0}%
              </p>
            </div>
            <div className="bg-blue-100 rounded-lg p-3">
              <p className="text-sm text-blue-700">Consistency Score</p>
              <p className="text-lg font-semibold text-blue-900">
                {quality_metrics.consistency_score?.toFixed(1) || 0}%
              </p>
            </div>
            <div className="bg-purple-100 rounded-lg p-3">
              <p className="text-sm text-purple-700">Language</p>
              <p className="text-lg font-semibold text-purple-900 capitalize">
                {quality_metrics.detected_language || 'Unknown'}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Processing Information */}
      <div>
        <h4 className="text-md font-semibold text-gray-700 mb-3">Processing Information</h4>
        <div className="bg-gray-50 rounded-lg p-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div>
              <p className="text-gray-600">Model Used</p>
              <p className="font-semibold text-gray-900">
                {analytics.processing_metrics?.model_used || metadata?.model_used || 'Whisper medium'}
              </p>
            </div>
            <div>
              <p className="text-gray-600">Processing Time</p>
              <p className="font-semibold text-gray-900">
                {analytics.processing_metrics?.processing_time ? 
                  `${analytics.processing_metrics.processing_time.toFixed(2)}s` : 
                  metadata?.processing_time || 'N/A'}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

const formatDuration = (seconds) => {
  if (!seconds) return '0:00';
  
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const secs = Math.floor(seconds % 60);
  
  if (hours > 0) {
    return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  }
  return `${minutes}:${secs.toString().padStart(2, '0')}`;
};

export default AnalyticsDashboard; 