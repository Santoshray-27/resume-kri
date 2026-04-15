// BackendStatus — small health indicator in the Topbar
import { useEffect, useState } from 'react';
import { checkHealth } from '../lib/api';
import { Circle } from 'lucide-react';

type Status = 'checking' | 'online' | 'offline';

export default function BackendStatus() {
  const [status, setStatus] = useState<Status>('checking');

  useEffect(() => {
    let cancelled = false;

    const check = async () => {
      try {
        await checkHealth();
        if (!cancelled) setStatus('online');
      } catch {
        if (!cancelled) setStatus('offline');
      }
    };

    check();
    const interval = setInterval(check, 30_000); // re-check every 30s
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, []);

  const config = {
    checking: { color: 'text-muted', bg: 'bg-surface border-border', label: 'Connecting...' },
    online:   { color: 'text-secondary-600', bg: 'bg-secondary-50 border-secondary-300', label: 'API Online' },
    offline:  { color: 'text-accent-600', bg: 'bg-accent-50 border-accent-200', label: 'API Offline' },
  }[status];

  return (
    <div
      title={status === 'offline' ? 'Backend not reachable on port 8000. Start your FastAPI server.' : 'Backend API status'}
      className={`hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-xs font-medium ${config.bg} ${config.color}`}
    >
      <Circle
        className={`w-2 h-2 fill-current ${status === 'checking' ? 'animate-pulse' : ''}`}
      />
      {config.label}
    </div>
  );
}
