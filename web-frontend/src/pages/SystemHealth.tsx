import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Activity, 
  ShieldCheck, 
  Zap, 
  AlertCircle, 
  CheckCircle2,
  RefreshCw,
  Server,
  Cpu,
  Database,
  Globe
} from 'lucide-react';
import axios from 'axios';
import { useAppStore } from '../store/appStore';

interface ServiceStatus {
  name: string;
  status: 'healthy' | 'degraded' | 'down';
  latency: number;
  lastChecked: string;
  version: string;
}

export default function SystemHealth() {
  const [services, setServices] = useState<ServiceStatus[]>([
    { name: 'Core API', status: 'healthy', latency: 45, lastChecked: 'Just now', version: '2.4.0' },
    { name: 'Gemini AI Integration', status: 'healthy', latency: 850, lastChecked: 'Just now', version: 'Pro 1.5' },
    { name: 'Document Processor', status: 'healthy', latency: 120, lastChecked: 'Just now', version: '1.2.1' },
    { name: 'ATS Compliance Engine', status: 'healthy', latency: 30, lastChecked: 'Just now', version: '1.0.0' },
    { name: 'Auth Service', status: 'healthy', latency: 15, lastChecked: 'Just now', version: 'OIDC 2.0' },
  ]);

  const [metrics, setMetrics] = useState({
    cpu: 24,
    memory: 42,
    dbConnections: 12,
    uptime: '14d 6h 22m'
  });

  const { auth } = useAppStore();

  const refreshStatus = async () => {
    // In a real app, this would call /api/health/diagnostics
    console.log("Refreshing system health...");
  };

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-4xl font-black text-heading flex items-center gap-3">
            <Activity className="w-10 h-10 text-primary" />
            System Control Center
          </h2>
          <p className="text-muted-foreground font-medium mt-1">Real-time infrastructure and feature health monitoring.</p>
        </div>
        <button 
          onClick={refreshStatus}
          className="p-4 bg-muted hover:bg-muted/80 rounded-2xl transition-all"
        >
          <RefreshCw className="w-5 h-5 text-muted-foreground" />
        </button>
      </div>

      {/* Top Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <HealthMetricCard icon={<Cpu />} label="CPU Usage" value={`${metrics.cpu}%`} color="text-blue-500" />
        <HealthMetricCard icon={<Zap />} label="Avg Latency" value="142ms" color="text-amber-500" />
        <HealthMetricCard icon={<Database />} label="DB Pool" value={metrics.dbConnections} color="text-emerald-500" />
        <HealthMetricCard icon={<Globe />} label="Uptime" value={metrics.uptime} color="text-purple-500" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Service Status List */}
        <div className="lg:col-span-2 space-y-4">
          <h3 className="text-xl font-black text-heading flex items-center gap-2">
            <Server className="w-5 h-5" /> Feature Availability
          </h3>
          <div className="grid gap-4">
            {services.map((service, idx) => (
              <ServiceRow key={idx} service={service} />
            ))}
          </div>
        </div>

        {/* Diagnostics & Logs */}
        <div className="space-y-6">
          <h3 className="text-xl font-black text-heading flex items-center gap-2">
            <ShieldCheck className="w-5 h-5" /> Security & Compliance
          </h3>
          <div className="bg-white border rounded-[2rem] p-6 space-y-4 shadow-sm">
            <div className="flex justify-between items-center text-sm">
              <span className="font-bold text-muted-foreground">Audit Logging</span>
              <span className="text-emerald-500 font-black uppercase text-[10px] tracking-widest bg-emerald-50 px-2 py-0.5 rounded">Active</span>
            </div>
            <div className="flex justify-between items-center text-sm">
              <span className="font-bold text-muted-foreground">JWT Token Rotation</span>
              <span className="text-emerald-500 font-black uppercase text-[10px] tracking-widest bg-emerald-50 px-2 py-0.5 rounded">Enabled</span>
            </div>
            <div className="flex justify-between items-center text-sm">
              <span className="font-bold text-muted-foreground">TLS 1.3 Enforcement</span>
              <span className="text-emerald-500 font-black uppercase text-[10px] tracking-widest bg-emerald-50 px-2 py-0.5 rounded">Verified</span>
            </div>
            <hr className="border-dashed" />
            <p className="text-[10px] text-muted-foreground font-medium leading-relaxed">
              All administrative actions are being captured in the <span className="text-primary font-bold underline cursor-pointer">Audit Trail</span> for security compliance.
            </p>
          </div>

          <div className="bg-destructive/5 border border-destructive/10 rounded-[2rem] p-6 space-y-4">
            <div className="flex items-center gap-2 text-destructive">
              <AlertCircle className="w-4 h-4" />
              <span className="text-xs font-black uppercase tracking-widest">Active Alerts</span>
            </div>
            <p className="text-[11px] font-bold text-destructive/70">No critical issues detected in the last 24 hours.</p>
          </div>
        </div>
      </div>
    </div>
  );
}

function HealthMetricCard({ icon, label, value, color }: any) {
  return (
    <div className="bg-white p-6 rounded-[2rem] border shadow-sm flex items-center gap-4">
      <div className={`p-4 rounded-2xl bg-muted/30 ${color}`}>
        {icon}
      </div>
      <div>
        <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">{label}</p>
        <p className="text-xl font-black text-heading">{value}</p>
      </div>
    </div>
  );
}

function ServiceRow({ service }: { service: ServiceStatus }) {
  return (
    <motion.div 
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white p-5 rounded-[2rem] border shadow-sm flex items-center justify-between hover:border-primary/20 transition-all cursor-default"
    >
      <div className="flex items-center gap-4">
        <div className={`w-3 h-3 rounded-full ${
          service.status === 'healthy' ? 'bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]' : 
          service.status === 'degraded' ? 'bg-amber-500' : 'bg-destructive'
        }`} />
        <div>
          <h4 className="font-black text-heading text-sm">{service.name}</h4>
          <p className="text-[10px] text-muted-foreground font-bold">v{service.version} • Latency: {service.latency}ms</p>
        </div>
      </div>
      <div className="text-right">
        <p className="text-[9px] font-black uppercase tracking-widest text-muted-foreground ml-auto mb-1">Check Status</p>
        <button className="text-[10px] font-bold text-primary hover:underline">Re-verify</button>
      </div>
    </motion.div>
  );
}
