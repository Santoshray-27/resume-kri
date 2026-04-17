import { motion } from 'framer-motion';
import type { ReactNode } from 'react';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

// Modern Section Card
export function SectionCard({ title, icon, children, className }: {
  title: string; icon: ReactNode; children: ReactNode; className?: string;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className={cn("bg-card rounded-2xl border p-6 shadow-modern hover:shadow-modern-hover transition-all duration-300", className)}
    >
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2.5 rounded-xl bg-primary/5 text-primary">
          {icon}
        </div>
        <h3 className="text-lg font-bold tracking-tight text-heading">{title}</h3>
      </div>
      <div>{children}</div>
    </motion.div>
  );
}

// Enhanced Form Field
export function FormField({ label, children, description }: {
  label: string; children: ReactNode; description?: string;
}) {
  return (
    <div className="space-y-2">
      <label className="text-sm font-semibold tracking-tight text-heading ml-1 uppercase opacity-70">
        {label}
      </label>
      {children}
      {description && (
        <p className="text-xs text-muted-foreground ml-1">{description}</p>
      )}
    </div>
  );
}

// Metric Card for Dashboard
export function MetricCard({ label, value, icon, trend, color = 'primary' }: {
  label: string; value: string | number; icon: ReactNode; trend?: string; color?: 'primary' | 'secondary' | 'accent';
}) {
  const colorMap = {
    primary: 'text-primary bg-primary/5',
    secondary: 'text-secondary bg-secondary/5',
    accent: 'text-foreground bg-foreground/5',
  };

  return (
    <motion.div
      whileHover={{ y: -4, transition: { duration: 0.2 } }}
      className="bg-card rounded-2xl p-6 border shadow-modern flex flex-col gap-4 relative overflow-hidden group"
    >
      <div className="absolute top-0 right-0 p-8 -mr-4 -mt-4 opacity-[0.03] group-hover:opacity-[0.06] transition-opacity">
        {icon}
      </div>

      <div className="flex items-center justify-between relative z-10">
        <div className={cn("p-2.5 rounded-xl", colorMap[color])}>
          {icon}
        </div>
        {trend && (
          <span className="text-[10px] font-bold px-2 py-1 rounded-full bg-emerald-500/10 text-emerald-600 dark:text-emerald-400">
            {trend}
          </span>
        )}
      </div>

      <div>
        <p className="text-[11px] font-bold uppercase tracking-[0.1em] text-muted-foreground mb-1">
          {label}
        </p>
        <p className="text-3xl font-black text-heading leading-none tracking-tight">
          {value}
        </p>
      </div>
    </motion.div>
  );
}

// Pill/Tag Chip
export function Chip({ label, variant = 'matched' }: { label: string; variant?: 'matched' | 'missing' }) {
  const isMatched = variant === 'matched';
  return (
    <motion.span
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className={cn(
        "inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold tracking-tight transition-colors",
        isMatched
          ? "bg-secondary/10 text-secondary-foreground border border-secondary/20"
          : "bg-destructive/5 text-destructive border border-destructive/10 opacity-80"
      )}
    >
      <span className={cn("w-1.5 h-1.5 rounded-full", isMatched ? "bg-secondary" : "bg-destructive")} />
      {label}
    </motion.span>
  );
}

// Premium Suggestion Card
export function SuggestionCard({ text, index, category }: { text: string; index: number; category?: string }) {
  return (
    <motion.div
      initial={{ opacity: 0, x: -10 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.05 }}
      whileHover={{ x: 4 }}
      className="group flex items-start gap-4 p-5 rounded-2xl bg-muted/30 hover:bg-muted/50 border border-transparent hover:border-border transition-all"
    >
      <div className="flex-shrink-0 w-8 h-8 rounded-lg bg-primary/10 text-primary flex items-center justify-center font-bold text-xs">
        {index + 1}
      </div>
      <div className="space-y-1">
        {category && (
          <span className="text-[10px] font-bold uppercase tracking-widest text-primary/60">{category}</span>
        )}
        <p className="text-body text-[13px] leading-relaxed font-medium group-hover:text-heading transition-colors">
          {text}
        </p>
      </div>
    </motion.div>
  );
}

// Skeleton Loader
export function Skeleton({ className }: { className?: string }) {
  return (
    <div className={cn("animate-pulse bg-muted rounded-xl", className)} />
  );
}

// Modern Button Component
export function Button({
  children,
  variant = 'primary',
  className,
  isLoading,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'destructive';
  isLoading?: boolean;
}) {
  const variants = {
    primary: "bg-primary text-primary-foreground shadow-lg shadow-primary/20 hover:bg-primary/90",
    secondary: "bg-secondary text-secondary-foreground hover:bg-secondary/90",
    outline: "border border-input bg-transparent hover:bg-accent hover:text-accent-foreground",
    ghost: "hover:bg-accent hover:text-accent-foreground",
    destructive: "bg-destructive text-destructive-foreground hover:bg-destructive/90",
  };

  return (
    <button
      className={cn(
        "inline-flex items-center justify-center rounded-xl px-6 py-3 text-sm font-semibold transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50 active:scale-95",
        variants[variant],
        className
      )}
      disabled={isLoading}
      {...props}
    >
      {isLoading ? (
        <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-current" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
        </svg>
      ) : null}
      {children}
    </button>
  );
}
