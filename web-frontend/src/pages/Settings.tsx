import { useState, useEffect } from 'react';
import { motion, type Variants } from 'framer-motion';
import { Settings, Save, TestTube, CheckCircle, XCircle, Wifi, Moon, ShieldCheck, Database } from 'lucide-react';
import { SectionCard, FormField, Button } from '../components/UI';
import { StatusBanner } from '../components/Feedback';
import { useAppStore } from '../store/appStore';

const pageVariants: Variants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.5, ease: "easeOut" } },
};

export default function SettingsPage() {
  const { settings, updateSettings } = useAppStore();
  const [connectionStatus, setConnectionStatus] = useState<'checking' | 'connected' | 'disconnected'>('checking');
  const [isTesting, setIsTesting] = useState(false);
  const [saveFeedback, setSaveFeedback] = useState(false);

  useEffect(() => {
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
    setSaveFeedback(true);
    setTimeout(() => setSaveFeedback(false), 3000);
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
      className="p-8 max-w-[1000px] mx-auto space-y-10"
    >
      {/* Header Area */}
      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-primary/10 text-primary text-[10px] font-black uppercase tracking-widest border border-primary/10">
          <Settings className="w-3 h-3" /> Preferences v2.0
        </div>
        <h2 className="text-4xl font-black tracking-tight text-heading">Settings</h2>
        <p className="text-muted-foreground text-sm max-w-xl font-medium">
          Manage your neural engine connections and application behavior.
        </p>
      </div>

      {saveFeedback && (
        <StatusBanner type="success" message="Neural settings successfully committed to local storage." />
      )}

      <div className="grid grid-cols-1 gap-8">
        {/* API Configuration */}
        <SectionCard title="Neural Engine Connectivity" icon={<Wifi className="w-5 h-5" />}>
          <div className="space-y-8 pt-2">
            <FormField
              label="Backend API Gateway"
              description="The primary endpoint for AI tailoring and PDF generation."
            >
              <input
                type="url"
                value={settings.apiUrl}
                onChange={(e) => updateSetting('apiUrl', e.target.value)}
                placeholder="http://localhost:8000"
                className="input-modern font-mono text-xs"
              />
            </FormField>

            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between p-6 bg-muted/30 rounded-2xl border gap-4">
              <div className="flex items-center space-x-4">
                <div className={`p-3 rounded-xl ${
                  connectionStatus === 'connected' ? 'bg-emerald-500/10 text-emerald-500' :
                  connectionStatus === 'disconnected' ? 'bg-destructive/10 text-destructive' :
                  'bg-primary/10 text-primary'
                }`}>
                  {connectionStatus === 'connected' && <CheckCircle className="w-6 h-6" />}
                  {connectionStatus === 'disconnected' && <XCircle className="w-6 h-6" />}
                  {connectionStatus === 'checking' && <Database className="w-6 h-6 animate-pulse" />}
                </div>

                <div>
                  <p className="font-bold text-heading text-sm uppercase tracking-tight">
                    System Handshake
                  </p>
                  <p className="text-xs text-muted-foreground font-medium">
                    {connectionStatus === 'connected' && 'Live connection established.'}
                    {connectionStatus === 'disconnected' && 'Target gateway unreachable.'}
                    {connectionStatus === 'checking' && 'Pinging neural gateway...'}
                  </p>
                </div>
              </div>

              <Button
                onClick={testConnection}
                disabled={isTesting}
                isLoading={isTesting}
                variant="outline"
                className="w-full sm:w-auto h-11 text-[10px] font-black uppercase tracking-widest px-8"
              >
                <TestTube className="w-4 h-4 mr-2" />
                Trigger Test
              </Button>
            </div>
          </div>
        </SectionCard>

        {/* Application Settings */}
        <SectionCard title="Interface & Intelligence" icon={<ShieldCheck className="w-5 h-5" />}>
          <div className="space-y-8 pt-2">
            <div className="flex items-center justify-between group p-2 rounded-xl hover:bg-muted/20 transition-colors">
              <div className="space-y-1">
                <label className="text-sm font-bold text-heading flex items-center gap-2">
                  <Moon className="w-4 h-4 text-primary" /> Dark Mode Override
                </label>
                <p className="text-xs text-muted-foreground font-medium">
                  Switch to a high-contrast dark environment.
                </p>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={settings.darkMode}
                  onChange={(e) => updateSetting('darkMode', e.target.checked)}
                  className="sr-only peer"
                />
                <div className="w-12 h-6 bg-muted rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[4px] after:left-[4px] after:bg-white after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-primary"></div>
              </label>
            </div>

            <div className="flex items-center justify-between group p-2 rounded-xl hover:bg-muted/20 transition-colors">
              <div className="space-y-1">
                <label className="text-sm font-bold text-heading flex items-center gap-2">
                  <Save className="w-4 h-4 text-primary" /> Active Persistence
                </label>
                <p className="text-xs text-muted-foreground font-medium">
                  Real-time synchronization of profile data.
                </p>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={settings.autoSave}
                  onChange={(e) => updateSetting('autoSave', e.target.checked)}
                  className="sr-only peer"
                />
                <div className="w-12 h-6 bg-muted rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[4px] after:left-[4px] after:bg-white after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-primary"></div>
              </label>
            </div>

            <FormField
              label="Neural Archive Depth"
              description="Maximum number of tailoring iterations stored in local memory (5-100)."
            >
              <input
                type="number"
                min="5"
                max="100"
                value={settings.maxHistoryItems}
                onChange={(e) => updateSetting('maxHistoryItems', parseInt(e.target.value))}
                className="input-modern max-w-[200px]"
              />
            </FormField>
          </div>
        </SectionCard>
      </div>

      {/* Save Button */}
      <div className="flex justify-center pt-10">
        <Button
          onClick={saveSettingsToStorage}
          className="h-16 px-12 text-sm font-black uppercase tracking-[0.2em] shadow-2xl shadow-primary/20"
        >
          <Save className="w-5 h-5 mr-3" />
          Synchronize Settings
        </Button>
      </div>
    </motion.div>
  );
}
