import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Shield, 
  Search, 
  Filter, 
  ChevronLeft, 
  ChevronRight, 
  History, 
  Eye, 
  User as UserIcon,
  Globe,
  Terminal
} from 'lucide-react';
import axios from 'axios';
import { Button, SectionCard } from '../components/UI';
import { useAppStore } from '../store/appStore';

interface AuditLog {
  id: number;
  user_id: number | null;
  action: string;
  resource_type: string;
  resource_id: string;
  ip_address: string;
  user_agent: string;
  status_code: number;
  request_method: string;
  request_path: string;
  created_at: string;
  before_state: any;
  after_state: any;
}

export default function AuditTrail() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(0);
  const [total, setTotal] = useState(0);
  const [filterAction, setFilterAction] = useState('');
  const [selectedLog, setSelectedLog] = useState<AuditLog | null>(null);

  const { auth } = useAppStore();

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`http://localhost:8000/api/admin/audit-logs`, {
        params: {
          skip: page * 20,
          limit: 20,
          action: filterAction || undefined
        },
        headers: { Authorization: `Bearer ${auth.token}` }
      });
      setLogs(response.data.logs);
      setTotal(response.data.total);
    } catch (err) {
      console.error('Failed to fetch audit logs', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, [page, filterAction]);

  return (
    <motion.div 
      initial={{ opacity: 0 }} 
      animate={{ opacity: 1 }} 
      className="p-8 max-w-7xl mx-auto space-y-8"
    >
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-black text-heading flex items-center gap-3">
            <Shield className="w-8 h-8 text-primary" />
            Security Audit Trail
          </h2>
          <p className="text-muted-foreground font-medium mt-1">
            Monitor system activity, user actions, and data modifications.
          </p>
        </div>

        <div className="flex items-center gap-4 bg-white p-2 rounded-2xl border shadow-sm">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <input 
              type="text" 
              placeholder="Filter action..." 
              className="pl-10 pr-4 py-2 bg-muted/30 border-none rounded-xl text-sm focus:ring-2 focus:ring-primary/20 w-64"
              value={filterAction}
              onChange={(e) => setFilterAction(e.target.value)}
            />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Logs Table */}
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-white rounded-3xl border shadow-modern overflow-hidden">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-muted/30 border-b">
                  <th className="px-6 py-4 text-[10px] font-black uppercase tracking-widest text-muted-foreground">Timestamp</th>
                  <th className="px-6 py-4 text-[10px] font-black uppercase tracking-widest text-muted-foreground">Action</th>
                  <th className="px-6 py-4 text-[10px] font-black uppercase tracking-widest text-muted-foreground">Resource</th>
                  <th className="px-6 py-4 text-[10px] font-black uppercase tracking-widest text-muted-foreground text-center">Status</th>
                  <th className="px-6 py-4"></th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {loading ? (
                  Array(5).fill(0).map((_, i) => (
                    <tr key={i} className="animate-pulse">
                      <td colSpan={5} className="px-6 py-8"><div className="h-4 bg-muted rounded w-full"></div></td>
                    </tr>
                  ))
                ) : logs.map((log) => (
                  <tr 
                    key={log.id} 
                    className={`hover:bg-primary/5 transition-colors cursor-pointer ${selectedLog?.id === log.id ? 'bg-primary/5' : ''}`}
                    onClick={() => setSelectedLog(log)}
                  >
                    <td className="px-6 py-4">
                      <p className="text-xs font-bold text-heading">
                        {new Date(log.created_at).toLocaleDateString()}
                      </p>
                      <p className="text-[10px] text-muted-foreground">
                        {new Date(log.created_at).toLocaleTimeString()}
                      </p>
                    </td>
                    <td className="px-6 py-4">
                      <span className="px-2 py-1 rounded-lg bg-muted text-[10px] font-black uppercase tracking-wider text-muted-foreground">
                        {log.action}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <p className="text-xs font-medium text-heading">{log.resource_type}</p>
                      <p className="text-[10px] text-muted-foreground truncate max-w-[100px]">{log.resource_id || 'N/A'}</p>
                    </td>
                    <td className="px-6 py-4 text-center">
                      <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                        log.status_code < 300 ? 'bg-emerald-50 text-emerald-600' : 'bg-destructive/10 text-destructive'
                      }`}>
                        {log.status_code}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-right">
                      <Eye className="w-4 h-4 text-muted-foreground" />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between px-2">
            <p className="text-xs text-muted-foreground font-medium">
              Showing {logs.length} of {total} logs
            </p>
            <div className="flex gap-2">
              <Button 
                variant="outline" 
                className="p-2" 
                disabled={page === 0}
                onClick={() => setPage(p => p - 1)}
              >
                <ChevronLeft className="w-4 h-4" />
              </Button>
              <Button 
                variant="outline" 
                className="p-2"
                disabled={(page + 1) * 20 >= total}
                onClick={() => setPage(p => p + 1)}
              >
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>

        {/* Details Panel */}
        <div className="lg:col-span-1">
          {selectedLog ? (
            <motion.div
              initial={{ x: 20, opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              className="bg-white rounded-3xl border shadow-modern p-8 sticky top-24 space-y-6"
            >
              <div className="flex items-center gap-3 border-b pb-6">
                <div className="p-3 rounded-2xl bg-primary/10 text-primary">
                  <History className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="font-black text-heading uppercase tracking-tighter">Event Details</h3>
                  <p className="text-[10px] text-muted-foreground">ID: {selectedLog.id}</p>
                </div>
              </div>

              <div className="space-y-4">
                <div className="flex items-center gap-3 text-sm">
                  <UserIcon className="w-4 h-4 text-muted-foreground" />
                  <span className="text-muted-foreground font-medium">User ID:</span>
                  <span className="font-bold text-heading">{selectedLog.user_id || 'Anonymous'}</span>
                </div>
                <div className="flex items-center gap-3 text-sm">
                  <Globe className="w-4 h-4 text-muted-foreground" />
                  <span className="text-muted-foreground font-medium">IP Address:</span>
                  <span className="font-bold text-heading">{selectedLog.ip_address}</span>
                </div>
                <div className="flex items-center gap-3 text-sm">
                  <Terminal className="w-4 h-4 text-muted-foreground" />
                  <span className="text-muted-foreground font-medium">Method:</span>
                  <span className="px-2 py-0.5 bg-muted rounded text-[10px] font-black text-muted-foreground">{selectedLog.request_method}</span>
                </div>
              </div>

              <div className="space-y-2">
                <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Request Path</p>
                <div className="bg-muted/30 p-3 rounded-xl break-all">
                  <p className="text-xs font-mono text-heading">{selectedLog.request_path}</p>
                </div>
              </div>

              {selectedLog.before_state && (
                <div className="space-y-2">
                  <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">State Delta</p>
                  <div className="bg-muted/50 p-4 rounded-xl space-y-2 overflow-x-auto">
                    <p className="text-[10px] font-bold text-muted-foreground">Changes detected</p>
                    <pre className="text-[10px] font-mono whitespace-pre-wrap">
                      {JSON.stringify(selectedLog.after_state, null, 2)}
                    </pre>
                  </div>
                </div>
              )}

              <div className="space-y-2">
                <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">User Agent</p>
                <p className="text-[10px] text-muted-foreground italic leading-relaxed">
                  {selectedLog.user_agent}
                </p>
              </div>
            </motion.div>
          ) : (
            <div className="h-full min-h-[400px] border-2 border-dashed rounded-3xl flex flex-col items-center justify-center p-8 text-center bg-muted/5">
              <div className="w-16 h-16 rounded-full bg-white shadow-sm flex items-center justify-center mb-4">
                <Eye className="w-8 h-8 text-muted-foreground/30" />
              </div>
              <p className="text-sm font-bold text-muted-foreground">Select an event to view details</p>
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
}
