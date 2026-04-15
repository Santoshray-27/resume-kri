// ATS Score Circular Widget
import { motion } from 'framer-motion';

interface ATSScoreProps {
  score: number;
}

function getScoreColor(score: number) {
  if (score >= 80) return { stroke: '#8CC7C4', label: 'Excellent', textColor: 'text-secondary-700' };
  if (score >= 60) return { stroke: '#2C687B', label: 'Good', textColor: 'text-primary-600' };
  if (score >= 40) return { stroke: '#f59e0b', label: 'Fair', textColor: 'text-amber-600' };
  return { stroke: '#DB1A1A', label: 'Poor', textColor: 'text-accent-600' };
}

export default function ATSScore({ score }: ATSScoreProps) {
  const { stroke, label, textColor } = getScoreColor(score);
  const radius = 52;
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference - (score / 100) * circumference;

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative w-36 h-36">
        <svg className="w-full h-full -rotate-90" viewBox="0 0 120 120">
          <circle cx="60" cy="60" r={radius} fill="none" stroke="#E8D4D4" strokeWidth="10" />
          <motion.circle
            cx="60" cy="60" r={radius} fill="none"
            stroke={stroke} strokeWidth="10"
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: dashOffset }}
            transition={{ duration: 1.2, ease: 'easeOut' }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <motion.span
            className="text-3xl font-black text-heading"
            initial={{ opacity: 0, scale: 0.5 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.5, type: 'spring' }}
          >
            {score}
          </motion.span>
          <span className="text-[10px] font-semibold text-muted uppercase tracking-wider">/ 100</span>
        </div>
      </div>
      <div className="text-center">
        <p className={`text-sm font-bold ${textColor}`}>{label} Match</p>
        <p className="text-xs text-muted">ATS Compatibility</p>
      </div>
    </div>
  );
}
