import { NavLink, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  Sparkles,
  History,
  FileText,
  Globe,
  Settings,
  Zap,
  ChevronRight,
  LogOut
} from 'lucide-react';
import { motion } from 'framer-motion';
import { useAppStore } from '../store/appStore';

const links = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/tailor', label: 'Tailor Resume', icon: Sparkles },
  { to: '/history', label: 'History', icon: History },
  { to: '/resumes', label: 'My Resumes', icon: FileText },
  { to: '/scraper', label: 'Job Scraper', icon: Globe },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function Sidebar() {
  const logout = useAppStore((state) => state.logout);
  const navigate = useNavigate();

  return (
    <aside className="fixed inset-y-0 left-0 w-64 glass border-r border-border hidden lg:flex flex-col z-50">
      <div className="p-8">
        <div className="flex items-center gap-2 mb-10">
          <div className="w-10 h-10 rounded-xl bg-primary flex items-center justify-center shadow-lg shadow-primary/30">
            <Zap className="text-white w-6 h-6 fill-current" />
          </div>
          <div>
            <h1 className="text-lg font-black tracking-tight text-heading leading-none">ResumeForge</h1>
            <span className="text-[10px] font-bold text-primary uppercase tracking-[0.2em]">Premium Pro</span>
          </div>
        </div>

        <nav className="space-y-1.5">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) => `
                group flex items-center justify-between px-4 py-3.5 rounded-xl text-sm font-semibold transition-all duration-200
                ${isActive
                  ? 'bg-primary text-white shadow-lg shadow-primary/20 scale-[1.02]'
                  : 'text-muted-foreground hover:bg-muted hover:text-heading'}
              `}
            >
              {({ isActive }) => (
                <>
                  <div className="flex items-center gap-3">
                    <link.icon className={`w-5 h-5 ${isActive ? 'text-white' : 'text-muted-foreground group-hover:text-primary transition-colors'}`} />
                    <span>{link.label}</span>
                  </div>
                  {isActive && (
                    <motion.div layoutId="active-indicator">
                      <ChevronRight className="w-4 h-4 text-white/70" />
                    </motion.div>
                  )}
                </>
              )}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="mt-auto p-6 space-y-4">
        <button
          onClick={() => { logout(); navigate('/login'); }}
          className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-semibold text-muted-foreground hover:bg-red-50 hover:text-red-600 transition-all duration-200"
        >
          <LogOut className="w-5 h-5" />
          <span>Logout</span>
        </button>

        <div className="p-5 rounded-2xl bg-primary/5 border border-primary/10 relative overflow-hidden group">
          <div className="absolute -right-4 -bottom-4 w-20 h-20 bg-primary/5 rounded-full blur-2xl group-hover:bg-primary/10 transition-colors" />
          <h4 className="text-xs font-black uppercase tracking-widest text-primary mb-2 relative z-10">Pro Account</h4>
          <p className="text-[11px] text-muted-foreground font-medium leading-relaxed relative z-10">
            You have unlimited AI tailoring credits available.
          </p>
        </div>
      </div>
    </aside>
  );
}
