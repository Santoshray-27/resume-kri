// Shared Small Components
import { motion } from 'framer-motion';
import type { ReactNode } from 'react';

// Section Card
export function SectionCard({ title, icon, children }: {
  title: string; icon: ReactNode; children: ReactNode;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="card card-hover shadow-sm"
    >
      <div className="flex items-center gap-2.5 mb-5">
        <div className="p-2 rounded-xl bg-slate-50 text-muted dark:bg-slate-800 dark:text-indigo-400">{icon}</div>
        <h3 className="section-title">{title}</h3>
      </div>
      <div>{children}</div>
    </motion.div>
  );
}

// Form Field
export function FormField({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="space-y-1.5">
      <label className="label">{label}</label>
      {children}
    </div>
  );
}

// Skeleton
export function Skeleton({ className = '' }: { className?: string }) {
  return <div className={`skeleton ${className}`} />;
}

// Metric Card
export function MetricCard({ label, value, icon, color = 'primary' }: {
  label: string; value: string | number; icon: ReactNode; color?: 'primary' | 'secondary' | 'accent';
}) {
  const colorMap = {
    primary: 'bg-white dark:bg-slate-900 border-border text-primary',
    secondary: 'bg-white dark:bg-slate-900 border-border text-secondary',
    accent: 'bg-white dark:bg-slate-900 border-border text-accent',
  };
  return (
    <motion.div
      whileHover={{ y: -2 }}
      className={`rounded-2xl border p-5 flex flex-col gap-2 shadow-sm ${colorMap[color]}`}
    >
      <div className="flex items-center justify-between">
        <span className="text-[10px] font-bold uppercase tracking-widest text-muted">{label}</span>
        <span className="text-muted/50">{icon}</span>
      </div>
      <p className="text-2xl font-black text-heading">{value}</p>
    </motion.div>
  );
}

// Tag Chip
export function Chip({ label, variant = 'matched' }: { label: string; variant?: 'matched' | 'missing' }) {
  return (
    <motion.span
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      className={variant === 'matched' ? 'chip-matched' : 'chip-missing'}
    >
      {variant === 'matched' ? '✓' : '✗'} {label}
    </motion.span>
  );
}

// Suggestion Card
export function SuggestionCard({ text, index }: { text: string; index: number }) {
  return (
    <motion.div
      initial={{ opacity: 0, x: -10 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.07 }}
      className="flex gap-3 p-4 rounded-xl bg-slate-50 dark:bg-slate-800/50 border border-border"
    >
      <span className="text-primary font-bold text-sm shrink-0">{index + 1}.</span>
      <p className="text-body text-sm leading-relaxed">{text}</p>
    </motion.div>
  );
}

// Toast-like feedback banner
export function StatusBanner({ type, message }: { type: 'success' | 'error' | 'loading'; message: string }) {
  const styles = {
    success: 'bg-secondary-50 border-secondary-200 text-secondary-700 dark:bg-secondary-900/20 dark:text-secondary-400',
    error: 'bg-accent-50 border-accent-200 text-accent-700 dark:bg-accent-900/20 dark:text-accent-400',
    loading: 'bg-slate-50 border-border text-muted dark:bg-slate-800 dark:text-slate-300',
  };
  return (
    <motion.div
      initial={{ opacity: 0, y: -8 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      className={`rounded-xl border px-4 py-3 text-sm font-medium flex items-center gap-2 ${styles[type]}`}
    >
      {type === 'loading' && (
        <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" strokeOpacity="0.25"/>
          <path d="M12 2a10 10 0 0 1 10 10" stroke="currentColor" strokeWidth="4" strokeLinecap="round"/>
        </svg>
      )}
      {message}
    </motion.div>
  );
}
