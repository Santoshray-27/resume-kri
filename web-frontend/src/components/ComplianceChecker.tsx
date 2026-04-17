import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  CheckCircle2, 
  AlertTriangle, 
  XCircle, 
  Wand2, 
  ShieldCheck,
  Search,
  Activity,
  ArrowRight
} from 'lucide-react';
import axios from 'axios';
import { Button } from './UI';
import { useAppStore } from '../store/appStore';

interface Issue {
  category: string;
  severity: string;
  message: string;
  fix_suggestion: string;
  auto_fixable: boolean;
}

interface ComplianceResult {
  score: number;
  status: string;
  issues: Issue[];
  compatibility: Record<string, boolean>;
}

export default function ComplianceChecker() {
  const [result, setResult] = useState<ComplianceResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [fixing, setFixing] = useState(false);
  
  const { resume, setResume, auth } = useAppStore();

  const checkCompliance = async () => {
    setLoading(true);
    try {
      const response = await axios.post('http://localhost:8000/api/compliance/check', resume, {
        headers: { Authorization: `Bearer ${auth.token}` }
      });
      setResult(response.data);
    } catch (err) {
      console.error('Compliance check failed', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAutoFix = async () => {
    setFixing(true);
    try {
      const response = await axios.post('http://localhost:8000/api/compliance/auto-fix', resume, {
        headers: { Authorization: `Bearer ${auth.token}` }
      });
      setResume(response.data);
      // Wait a bit then re-check
      setTimeout(checkCompliance, 500);
    } catch (err) {
      console.error('Auto-fix failed', err);
    } finally {
      setFixing(false);
    }
  };

  useEffect(() => {
    if (resume) checkCompliance();
  }, []);

  return (
    <div className="bg-white rounded-3xl border shadow-modern p-8 space-y-8">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="p-3 rounded-2xl bg-secondary/10 text-secondary">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <h3 className="text-xl font-black text-heading">ATS Compliance</h3>
            <p className="text-xs text-muted-foreground font-medium">Validation against Workday, Greenhouse & iCIMS</p>
          </div>
        </div>

        {result && (
          <div className="flex items-center gap-6">
            <div className="text-right">
              <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Score</p>
              <p className={`text-2xl font-black ${
                result.score >= 80 ? 'text-emerald-500' : result.score >= 60 ? 'text-amber-500' : 'text-destructive'
              }`}>{result.score}/100</p>
            </div>
            <div className={`px-4 py-2 rounded-2xl text-xs font-black uppercase tracking-widest ${
              result.score >= 80 ? 'bg-emerald-50 text-emerald-600' : 'bg-amber-50 text-amber-600'
            }`}>
              {result.status}
            </div>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {result && Object.entries(result.compatibility).map(([name, compatible]) => (
          <div key={name} className="p-3 rounded-2xl border flex items-center justify-between bg-muted/20">
            <span className="text-[10px] font-bold text-muted-foreground">{name}</span>
            {compatible ? (
              <CheckCircle2 className="w-4 h-4 text-emerald-500" />
            ) : (
              <AlertTriangle className="w-4 h-4 text-amber-500" />
            )}
          </div>
        ))}
      </div>

      <div className="space-y-4">
        <h4 className="text-xs font-black uppercase tracking-tighter text-muted-foreground flex items-center gap-2">
          <Activity className="w-4 h-4" /> Detected Optimization Points
        </h4>

        {loading ? (
          <div className="space-y-3">
            {[1, 2, 3].map(i => <div key={i} className="h-16 bg-muted/30 animate-pulse rounded-2xl" />)}
          </div>
        ) : (
          <div className="space-y-3">
            {result?.issues.length === 0 ? (
              <div className="p-12 text-center border-2 border-dashed rounded-3xl space-y-2">
                <CheckCircle2 className="w-10 h-10 text-emerald-500 mx-auto" strokeWidth={1.5} />
                <p className="text-sm font-bold text-heading">Perfect Compliance!</p>
                <p className="text-xs text-muted-foreground">Your resume is optimized for all major ATS parsers.</p>
              </div>
            ) : result?.issues.map((issue, idx) => (
              <motion.div 
                key={idx}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                className="p-4 rounded-2xl border bg-white flex items-start gap-4 hover:shadow-sm transition-all"
              >
                <div className={`p-2 rounded-xl mt-1 ${
                  issue.severity === 'Critical' ? 'bg-destructive/10 text-destructive' : 'bg-amber-50 text-amber-500'
                }`}>
                  {issue.severity === 'Critical' ? <XCircle className="w-4 h-4" /> : <AlertTriangle className="w-4 h-4" />}
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">{issue.category}</span>
                    <span className={`text-[9px] font-bold px-1.5 py-0.5 rounded ${
                      issue.severity === 'Critical' ? 'bg-destructive/10 text-destructive' : 'bg-amber-100 text-amber-700'
                    }`}>
                      {issue.severity}
                    </span>
                  </div>
                  <p className="text-sm font-bold text-heading mb-1">{issue.message}</p>
                  <p className="text-xs text-muted-foreground font-medium">{issue.fix_suggestion}</p>
                </div>
                {issue.auto_fixable && (
                   <div className="p-2 bg-emerald-50 text-emerald-600 rounded-lg">
                     <Wand2 className="w-4 h-4" />
                   </div>
                )}
              </motion.div>
            ))}
          </div>
        )}
      </div>

      <div className="pt-4 flex gap-4">
        <Button 
          onClick={checkCompliance} 
          variant="outline" 
          isLoading={loading}
          className="flex-1 rounded-2xl h-14 font-black uppercase tracking-widest"
        >
          <Search className="w-4 h-4 mr-2" /> Re-Scan
        </Button>
        <Button 
          onClick={handleAutoFix} 
          disabled={!result?.issues.some(i => i.auto_fixable)}
          isLoading={fixing}
          className="flex-1 rounded-2xl h-14 font-black uppercase tracking-widest shadow-lg shadow-emerald-500/20 bg-emerald-600 hover:bg-emerald-700"
        >
          <Wand2 className="w-4 h-4 mr-2" /> One-Click Fix
        </Button>
      </div>
    </div>
  );
}
