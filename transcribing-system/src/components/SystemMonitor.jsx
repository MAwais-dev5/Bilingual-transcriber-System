import React, { useState, useEffect } from 'react';

const SystemMonitor = ({ isVisible, onClose }) => {
  const [systemInfo, setSystemInfo] = useState({
    diskSpace: null,
    memory: null,
    modelStatus: 'unknown',
    loadingProgress: ''
  });

  useEffect(() => {
    if (!isVisible) return;

    const fetchSystemInfo = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/system-info');
        if (response.ok) {
          const data = await response.json();
          setSystemInfo(data);
        }
      } catch (error) {
        console.error('Failed to fetch system info:', error);
      }
    };

    fetchSystemInfo();
    const interval = setInterval(fetchSystemInfo, 5000); // Update every 5 seconds

    return () => clearInterval(interval);
  }, [isVisible]);

  if (!isVisible) return null;

  const getStatusColor = (status) => {
    switch (status) {
      case 'ready': return 'text-green-600';
      case 'loading': return 'text-yellow-600';
      case 'error': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'ready': return '✅';
      case 'loading': return '⏳';
      case 'error': return '❌';
      default: return '❓';
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-semibold">System Monitor</h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700"
          >
            ✕
          </button>
        </div>

        <div className="space-y-4">
          {/* Disk Space */}
          <div className="border rounded-lg p-4">
            <h3 className="font-medium mb-2">💾 Disk Space</h3>
            {systemInfo.diskSpace ? (
              <div>
                <div className="flex justify-between text-sm">
                  <span>Available:</span>
                  <span className={systemInfo.diskSpace.available < 5 ? 'text-red-600' : 'text-green-600'}>
                    {systemInfo.diskSpace.available.toFixed(1)}GB
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                  <div
                    className="bg-blue-600 h-2 rounded-full"
                    style={{ width: `${systemInfo.diskSpace.percentage}%` }}
                  ></div>
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {systemInfo.diskSpace.used.toFixed(1)}GB used of {systemInfo.diskSpace.total.toFixed(1)}GB
                </div>
              </div>
            ) : (
              <div className="text-gray-500">Loading...</div>
            )}
          </div>

          {/* Memory Usage */}
          <div className="border rounded-lg p-4">
            <h3 className="font-medium mb-2">🧠 Memory Usage</h3>
            {systemInfo.memory ? (
              <div>
                <div className="flex justify-between text-sm">
                  <span>Available:</span>
                  <span className={systemInfo.memory.available < 4 ? 'text-red-600' : 'text-green-600'}>
                    {systemInfo.memory.available.toFixed(1)}GB
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                  <div
                    className="bg-green-600 h-2 rounded-full"
                    style={{ width: `${systemInfo.memory.percentage}%` }}
                  ></div>
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {systemInfo.memory.used.toFixed(1)}GB used of {systemInfo.memory.total.toFixed(1)}GB
                </div>
              </div>
            ) : (
              <div className="text-gray-500">Loading...</div>
            )}
          </div>

          {/* Model Status */}
          <div className="border rounded-lg p-4">
            <h3 className="font-medium mb-2">🤖 Model Status</h3>
            <div className="flex items-center space-x-2">
              <span className="text-lg">{getStatusIcon(systemInfo.modelStatus)}</span>
              <span className={getStatusColor(systemInfo.modelStatus)}>
                {systemInfo.modelStatus.charAt(0).toUpperCase() + systemInfo.modelStatus.slice(1)}
              </span>
            </div>
            {systemInfo.loadingProgress && (
              <div className="text-sm text-gray-600 mt-2">
                {systemInfo.loadingProgress}
              </div>
            )}
          </div>

          {/* Recommendations */}
          <div className="border rounded-lg p-4 bg-blue-50">
            <h3 className="font-medium mb-2 text-blue-800">💡 Recommendations</h3>
            <ul className="text-sm text-blue-700 space-y-1">
              {systemInfo.diskSpace && systemInfo.diskSpace.available < 5 && (
                <li>• Free up disk space (need at least 5GB)</li>
              )}
              {systemInfo.memory && systemInfo.memory.available < 4 && (
                <li>• Close other applications to free memory</li>
              )}
              {systemInfo.modelStatus === 'loading' && (
                <li>• Model loading may take several minutes on first run</li>
              )}
              {systemInfo.modelStatus === 'error' && (
                <li>• Try restarting the application</li>
              )}
            </ul>
          </div>
        </div>

        <div className="mt-6 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-gray-200 text-gray-700 rounded hover:bg-gray-300"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

export default SystemMonitor; 