import { motion } from 'framer-motion';
import { BookOpen, AlertCircle, CheckCircle2 } from 'lucide-react';

interface ReadabilityIndicatorProps {
  score: number;
  level: string;
}

export default function ReadabilityIndicator({ score, level }: ReadabilityIndicatorProps) {
  const getStatusColor = (s: number) => {
    if (s >= 80) return 'text-emerald-500 bg-emerald-50 border-emerald-100';
    if (s >= 60) return 'text-amber-500 bg-amber-50 border-amber-100';
    return 'text-destructive bg-destructive/10 border-destructive/20';
  };

  return (
    <div className={`p-4 rounded-2xl border flex items-center justify-between gap-4 transition-all duration-500 ${getStatusColor(score)}`}>
      <div className="flex items-center gap-3">
        <div className="p-2 bg-white rounded-xl shadow-sm">
          <BookOpen className="w-5 h-5" />
        </div>
        <div>
          <p className="text-[10px] font-black uppercase tracking-widest opacity-70">Readability</p>
          <h4 className="font-black text-sm">{level}</h4>
        </div>
      </div>

      <div className="flex flex-col items-end">
        <span className="text-xl font-black">{score}%</span>
        <div className="flex items-center gap-1 mt-0.5">
          {score >= 60 ? (
            <CheckCircle2 className="w-3 h-3" />
          ) : (
            <AlertCircle className="w-3 h-3" />
          )}
          <span className="text-[9px] font-bold uppercase tracking-wider">
            {score >= 80 ? 'Optimal' : score >= 60 ? 'Needs Polish' : 'Too Dense'}
          </span>
        </div>
      </div>
    </div>
  );
}
