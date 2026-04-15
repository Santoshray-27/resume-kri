import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Settings, Save, TestTube, CheckCircle, XCircle, Wifi } from 'lucide-react';
import { SectionCard, FormField } from '../components/UI';
import { useAppStore } from '../store/appStore';

const pageVariants = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.35 } },
};

export default function SettingsPage() {
  const { settings, updateSettings } = useAppStore();
  const [connectionStatus, setConnectionStatus] = useState<'checking' | 'connected' | 'disconnected'>('checking');
  const [isTesting, setIsTesting] = useState(false);

  useEffect(() => {
    // Load settings from localStorage on mount
    const saved = localStorage.getItem('resumeforge-settings');
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        updateSettings(parsed);
      } catch (e) {
        console.error('Failed to parse settings:', e);
      }
    }
  }, [updateSettings]);

  const saveSettingsToStorage = () => {
    localStorage.setItem('resumeforge-settings', JSON.stringify(settings));
    alert('Settings saved successfully!');
  };

  const testConnection = async () => {
    setIsTesting(true);
    setConnectionStatus('checking');

    try {
      const response = await fetch(`${settings.apiUrl}/api/health`);
      if (response.ok) {
        setConnectionStatus('connected');
      } else {
        setConnectionStatus('disconnected');
      }
    } catch (error) {
      console.error('Connection test failed:', error);
      setConnectionStatus('disconnected');
    } finally {
      setIsTesting(false);
    }
  };

  const updateSetting = (key: string, value: any) => {
    updateSettings({ [key]: value });
  };

  return (
    <motion.div
      variants={pageVariants}
      initial="initial"
      animate="animate"
      className="max-w-4xl mx-auto space-y-6"
    >
      {/* Header */}
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
          <Settings className="inline-block w-8 h-8 mr-3" />
          Settings
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          Configure your ResumeForge experience
        </p>
      </div>

      {/* API Configuration */}
      <SectionCard title="API Configuration" icon={<Wifi className="w-5 h-5" />}>
        <div className="space-y-4">
          <FormField label="Backend API URL">
            <input
              type="url"
              value={settings.apiUrl}
              onChange={(e) => updateSetting('apiUrl', e.target.value)}
              placeholder="http://localhost:8000"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
            />
          </FormField>

          <div className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
            <div className="flex items-center space-x-3">
              {connectionStatus === 'connected' && <CheckCircle className="w-5 h-5 text-green-500" />}
              {connectionStatus === 'disconnected' && <XCircle className="w-5 h-5 text-red-500" />}
              {connectionStatus === 'checking' && <div className="w-5 h-5 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />}

              <div>
                <p className="font-medium text-gray-900 dark:text-white">
                  Backend Connection
                </p>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  {connectionStatus === 'connected' && 'Connected to backend API'}
                  {connectionStatus === 'disconnected' && 'Unable to connect to backend API'}
                  {connectionStatus === 'checking' && 'Testing connection...'}
                </p>
              </div>
            </div>

            <button
              onClick={testConnection}
              disabled={isTesting}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <TestTube className="w-4 h-4" />
              <span>Test Connection</span>
            </button>
          </div>
        </div>
      </SectionCard>

      {/* Application Settings */}
      <SectionCard title="Application Settings" icon={<Settings className="w-5 h-5" />}>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <label className="font-medium text-gray-900 dark:text-white">Dark Mode</label>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Enable dark theme for better visibility in low light
              </p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={settings.darkMode}
                onChange={(e) => updateSetting('darkMode', e.target.checked)}
                className="sr-only peer"
              />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 dark:peer-focus:ring-blue-800 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-blue-600"></div>
            </label>
          </div>

          <div className="flex items-center justify-between">
            <div>
              <label className="font-medium text-gray-900 dark:text-white">Auto-save</label>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Automatically save your resume changes
              </p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={settings.autoSave}
                onChange={(e) => updateSetting('autoSave', e.target.checked)}
                className="sr-only peer"
              />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 dark:peer-focus:ring-blue-800 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-blue-600"></div>
            </label>
          </div>

          <FormField label="Maximum History Items">
            <input
              type="number"
              min="5"
              max="100"
              value={settings.maxHistoryItems}
              onChange={(e) => updateSetting('maxHistoryItems', parseInt(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
            />
            <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
              Number of tailoring history items to keep (5-100)
            </p>
          </FormField>
        </div>
      </SectionCard>

      {/* Save Button */}
      <div className="flex justify-center pt-6">
        <button
          onClick={saveSettingsToStorage}
          className="flex items-center space-x-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
        >
          <Save className="w-5 h-5" />
          <span>Save Settings</span>
        </button>
      </div>
    </motion.div>
  );
}