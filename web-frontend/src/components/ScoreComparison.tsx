import { motion } from 'framer-motion';
import { TrendingUp, ArrowRight, CheckCircle2, AlertCircle, Info } from 'lucide-react';
import { CircularProgress } from './CircularProgress';
import type { ComparisonReport } from '../types/resume';

interface ScoreComparisonProps {
  report: ComparisonReport;
}

export default function ScoreComparison({ report }: ScoreComparisonProps) {
  const { before_score, after_score, improvement } = report;

  return (
    <div className="space-y-8">
      {/* Visual Comparison */}
      <div className="bg-card rounded-3xl border p-8 shadow-modern">
        <div className="flex flex-col md:flex-row items-center justify-around gap-8">
          <div className="flex flex-col items-center gap-4">
            <span className="text-[10px] font-black uppercase tracking-widest text-muted-foreground opacity-60">Before Tailoring</span>
            <CircularProgress value={before_score.overall_score} size={140} color="#94a3b8" />
          </div>

          <div className="flex flex-col items-center gap-2">
            <div className="bg-emerald-500/10 text-emerald-600 px-4 py-2 rounded-full flex items-center gap-2 border border-emerald-500/20">
              <TrendingUp className="w-4 h-4" />
              <span className="text-sm font-black">+{improvement}% Improvement</span>
            </div>
            <ArrowRight className="w-8 h-8 text-muted-foreground/30 hidden md:block" />
          </div>

          <div className="flex flex-col items-center gap-4">
            <span className="text-[10px] font-black uppercase tracking-widest text-primary">After Tailoring</span>
            <CircularProgress value={after_score.overall_score} size={140} color="#DB1A1A" />
          </div>
        </div>
      </div>

      {/* Score Breakdown */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {after_score.breakdown.map((item, idx) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.1 }}
            className="bg-white rounded-2xl border border-border p-6 shadow-sm hover:shadow-md transition-all"
          >
            <div className="flex items-center justify-between mb-4">
              <h4 className="font-bold text-heading flex items-center gap-2">
                {item.score >= 80 ? (
                  <CheckCircle2 className="w-4 h-4 text-emerald-500" />
                ) : (
                  <AlertCircle className="w-4 h-4 text-amber-500" />
                )}
                {item.category}
              </h4>
              <span className={`text-xs font-black px-2 py-1 rounded-lg ${
                item.score >= 80 ? 'bg-emerald-50 text-emerald-600' : 'bg-amber-50 text-amber-600'
                }`}>
                {item.score}/100
              </span>
            </div>
            <p className="text-xs text-muted-foreground mb-4 leading-relaxed">
              {item.feedback}
            </p>
            <div className="bg-muted/30 rounded-xl p-3 flex items-start gap-3 border border-border/50">
              <div className="p-1 rounded-lg bg-primary/10 text-primary mt-0.5">
                <Info className="w-3 h-3" />
              </div>
              <div>
                <p className="text-[10px] font-bold text-primary uppercase tracking-wider mb-1">Action Required</p>
                <p className="text-[11px] font-medium text-heading leading-snug">{item.action_item}</p>
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
