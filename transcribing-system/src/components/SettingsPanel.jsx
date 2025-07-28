import { Languages, Volume2, Settings as SettingsIcon } from 'lucide-react';

const SettingsPanel = ({ settings, onSettingsChange }) => {
  const handleChange = (key, value) => {
    onSettingsChange({
      ...settings,
      [key]: value
    });
  };

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900 flex items-center">
        <SettingsIcon className="h-5 w-5 mr-2" />
        Transcription Settings
      </h3>
      
      {/* Language Selection */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
          <Languages className="h-4 w-4 mr-2" />
          Language Detection
        </label>
        <select
          value={settings.language}
          onChange={(e) => handleChange('language', e.target.value)}
          className="input-field"
        >
          <option value="auto">Auto-detect</option>
          <option value="ur">Urdu</option>
          <option value="en">English</option>
          <option value="hi">Hindi</option>
          <option value="ar">Arabic</option>
        </select>
      </div>

      {/* Translation Settings */}
      <div className="space-y-3">
        <div className="flex items-center">
          <input
            type="checkbox"
            id="enableTranslation"
            checked={settings.enableTranslation}
            onChange={(e) => handleChange('enableTranslation', e.target.checked)}
            className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label htmlFor="enableTranslation" className="ml-2 block text-sm text-gray-700">
            Enable Translation
          </label>
        </div>
        
        {settings.enableTranslation && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Translate to:
            </label>
            <select
              value={settings.translationTarget}
              onChange={(e) => handleChange('translationTarget', e.target.value)}
              className="input-field"
            >
              <option value="en">English</option>
              <option value="ur">Urdu</option>
              <option value="hi">Hindi</option>
              <option value="ar">Arabic</option>
            </select>
          </div>
        )}
      </div>

      {/* Audio Processing */}
      <div className="space-y-3">
        <h4 className="text-sm font-medium text-gray-700 flex items-center">
          <Volume2 className="h-4 w-4 mr-2" />
          Audio Processing
        </h4>
        
        <div className="flex items-center">
          <input
            type="checkbox"
            id="noiseReduction"
            checked={settings.noiseReduction}
            onChange={(e) => handleChange('noiseReduction', e.target.checked)}
            className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label htmlFor="noiseReduction" className="ml-2 block text-sm text-gray-700">
            Noise Reduction
          </label>
        </div>
        
        <div className="flex items-center">
          <input
            type="checkbox"
            id="normalizeAudio"
            checked={settings.normalizeAudio}
            onChange={(e) => handleChange('normalizeAudio', e.target.checked)}
            className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label htmlFor="normalizeAudio" className="ml-2 block text-sm text-gray-700">
            Normalize Audio
          </label>
        </div>
      </div>

      {/* Model Size */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Model Size
        </label>
        <select
          value={settings.modelSize}
          onChange={(e) => handleChange('modelSize', e.target.value)}
          className="input-field"
        >
          <option value="tiny">Tiny (Fastest)</option>
          <option value="base">Base (Fast)</option>
          <option value="small">Small (Balanced)</option>
          <option value="medium">Medium (Recommended)</option>
          <option value="large">Large (Most Accurate)</option>
        </select>
        <p className="text-xs text-gray-500 mt-1">
          Larger models are more accurate but slower
        </p>
      </div>

      {/* Info Section */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
        <h4 className="text-sm font-medium text-blue-900 mb-2">Tips:</h4>
        <ul className="text-xs text-blue-800 space-y-1">
          <li>• Auto-detect works best for mixed language content</li>
          <li>• Enable translation for bilingual output</li>
          <li>• Noise reduction improves accuracy for noisy audio</li>
          <li>• Medium model offers best balance of speed and accuracy</li>
        </ul>
      </div>
    </div>
  );
};

export default SettingsPanel; 