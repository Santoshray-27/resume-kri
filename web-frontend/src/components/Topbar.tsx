// Topbar Component
import { motion } from 'framer-motion';
import { Menu, CheckCircle, Clock, User, Sun, Moon } from 'lucide-react';
import { useAppStore, getProfileCompletion } from '../store/appStore';
import BackendStatus from './BackendStatus';

interface TopbarProps {
  title: string;
}

export default function Topbar({ title }: TopbarProps) {
  const { resume, isSaved, savedAt, settings, updateSettings, toggleSidebar } = useAppStore();
  const completion = getProfileCompletion(resume);

  return (
    <header className="sticky top-0 z-30 bg-surface/80 backdrop-blur-md border-b border-border flex items-center gap-4 px-4 md:px-6 h-14 shrink-0">
      {/* Mobile menu button */}
      <button
        onClick={toggleSidebar}
        className="lg:hidden p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 text-muted transition-colors"
      >
        <Menu className="w-5 h-5" />
      </button>

      {/* Page title */}
      <h1 className="text-heading font-bold text-lg tracking-tight flex-1">{title}</h1>

      {/* Status indicators */}
      <div className="flex items-center gap-2 sm:gap-4">
        {/* Backend API status */}
        <BackendStatus />

        {/* Save status */}
        <motion.div
          key={isSaved ? 'saved' : 'unsaved'}
          initial={{ opacity: 0, y: -4 }}
          animate={{ opacity: 1, y: 0 }}
          className="hidden sm:flex items-center gap-1.5 text-[11px] font-medium"
        >
          {isSaved ? (
            <><CheckCircle className="w-3 h-3 text-secondary" />
            <span className="text-secondary">{savedAt && `Saved at ${savedAt}`}</span></>
          ) : (
            <><Clock className="w-3 h-3 text-muted" />
            <span className="text-muted">Unsaved</span></>
          )}
        </motion.div>

        {/* Completion */}
        <div className="hidden md:flex items-center gap-2 bg-slate-50 dark:bg-slate-800/50 border border-border rounded-lg px-2 py-1">
          <div className="w-16 h-1 bg-slate-200 dark:bg-slate-700 rounded-full overflow-hidden">
            <motion.div
              className="h-full bg-primary rounded-full"
              initial={{ width: 0 }}
              animate={{ width: `${completion}%` }}
              transition={{ duration: 0.6, ease: 'easeOut' }}
            />
          </div>
          <span className="text-[10px] font-bold text-muted">{completion}%</span>
        </div>

        <div className="h-4 w-px bg-border mx-1 hidden sm:block" />

        {/* Theme Toggle */}
        <button
          onClick={() => updateSettings({ darkMode: !settings.darkMode })}
          className="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 text-muted transition-colors"
        >
          {settings.darkMode ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>

        {/* User avatar */}
        <div className="flex items-center gap-2 bg-slate-50 dark:bg-slate-800/50 border border-border rounded-lg px-2 py-1">
          <div className="w-5 h-5 rounded-full bg-primary flex items-center justify-center">
            <User className="w-3 h-3 text-white" />
          </div>
          <span className="text-xs font-semibold text-heading hidden sm:block max-w-[80px] truncate">
            {resume.personalInfo.name || 'Profile'}
          </span>
        </div>
      </div>
    </header>
  );
}
