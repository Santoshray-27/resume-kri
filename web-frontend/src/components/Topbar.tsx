import { Bell, Moon, Sun, Search, User, LogOut } from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';

export default function Topbar({ title }: { title: string }) {
  const { settings, toggleDarkMode, auth, logout } = useAppStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const displayName = auth.user?.full_name || auth.user?.email || 'User';
  const initials = displayName
    .split(' ')
    .map((n: string) => n[0])
    .slice(0, 2)
    .join('')
    .toUpperCase();

  return (
    <header className="sticky top-0 z-40 w-full glass border-b border-border px-8 py-4 flex items-center justify-between transition-all duration-200">
      <div>
        <motion.h2
          key={title}
          initial={{ opacity: 0, x: -10 }}
          animate={{ opacity: 1, x: 0 }}
          className="text-xl font-extrabold tracking-tight text-heading"
        >
          {title}
        </motion.h2>
      </div>

      <div className="flex items-center gap-6">
        <div className="relative hidden md:block group">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground group-focus-within:text-primary transition-colors" />
          <input
            type="text"
            placeholder="Search resources..."
            className="h-10 pl-10 pr-4 rounded-xl bg-muted/50 border-transparent focus:bg-white dark:focus:bg-slate-900 border focus:border-primary/20 text-xs font-medium w-64 transition-all outline-none"
          />
        </div>

        <div className="flex items-center gap-2 border-l border-border pl-6">
          <button
            onClick={toggleDarkMode}
            className="p-2.5 rounded-xl hover:bg-muted text-muted-foreground hover:text-primary transition-all active:scale-90"
          >
            {settings.darkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
          </button>

          <button className="p-2.5 rounded-xl hover:bg-muted text-muted-foreground hover:text-primary transition-all relative active:scale-90">
            <Bell className="w-5 h-5" />
            <span className="absolute top-2.5 right-2.5 w-2 h-2 bg-primary rounded-full border-2 border-white dark:border-slate-900" />
          </button>

          <div className="flex items-center gap-2 ml-2">
            <div className="flex items-center gap-3 p-1.5 pr-3 rounded-xl hover:bg-muted transition-all group">
              <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center text-primary text-xs font-black shadow-sm">
                {initials || <User className="w-4 h-4" />}
              </div>
              <div className="hidden sm:block text-left">
                <p className="text-xs font-bold text-heading leading-none mb-0.5">{displayName}</p>
                <p className="text-[10px] text-muted-foreground font-medium uppercase tracking-wider">{auth.user?.email}</p>
              </div>
            </div>

            <button
              onClick={handleLogout}
              title="Logout"
              className="p-2.5 rounded-xl hover:bg-red-50 text-muted-foreground hover:text-red-600 transition-all active:scale-90"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
