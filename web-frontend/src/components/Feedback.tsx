import { motion, AnimatePresence } from 'framer-motion';
import { AlertCircle, CheckCircle2, Loader2, Info, X } from 'lucide-react';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

type BannerType = 'success' | 'error' | 'info' | 'loading';

interface StatusBannerProps {
  type: BannerType;
  message: string;
  onClose?: () => void;
  className?: string;
}

export function StatusBanner({ type, message, onClose, className }: StatusBannerProps) {
  const styles = {
    success: 'bg-emerald-500/10 border-emerald-500/20 text-emerald-600 dark:text-emerald-400',
    error: 'bg-destructive/10 border-destructive/20 text-destructive',
    info: 'bg-secondary/10 border-secondary/20 text-secondary-foreground',
    loading: 'bg-primary/5 border-primary/10 text-primary',
  };

  const icons = {
    success: <CheckCircle2 className="w-5 h-5" />,
    error: <AlertCircle className="w-5 h-5" />,
    info: <Info className="w-5 h-5" />,
    loading: <Loader2 className="w-5 h-5 animate-spin" />,
  };

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, y: -10, scale: 0.98 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        exit={{ opacity: 0, scale: 0.98 }}
        className={cn(
          "flex items-center gap-4 px-5 py-4 rounded-2xl border shadow-sm transition-all",
          styles[type],
          className
        )}
      >
        <div className="flex-shrink-0">
          {icons[type]}
        </div>
        <p className="flex-1 text-sm font-semibold leading-relaxed tracking-tight">
          {message}
        </p>
        {onClose && (
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-black/5 transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        )}
      </motion.div>
    </AnimatePresence>
  );
}

export function EmptyState({
  title,
  description,
  icon: Icon,
  action
}: {
  title: string;
  description: string;
  icon: any;
  action?: React.ReactNode;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex flex-col items-center justify-center p-12 text-center space-y-6"
    >
      <div className="w-20 h-20 rounded-3xl bg-muted/50 flex items-center justify-center">
        <Icon className="w-10 h-10 text-muted-foreground opacity-40" />
      </div>
      <div className="max-w-[320px] space-y-2">
        <h4 className="text-xl font-bold text-heading">{title}</h4>
        <p className="text-sm text-muted-foreground font-medium">{description}</p>
      </div>
      {action && (
        <div className="pt-2">
          {action}
        </div>
      )}
    </motion.div>
  );
}
