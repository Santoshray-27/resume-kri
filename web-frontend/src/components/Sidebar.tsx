// Sidebar Navigation Component
import { NavLink, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { LayoutDashboard, Sparkles, History, X, FileText, ChevronRight, Settings, Globe, FolderOpen } from 'lucide-react';
import { useAppStore } from '../store/appStore';

const navItems = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/resumes', label: 'Resume Manager', icon: FolderOpen },
  { to: '/scraper', label: 'Job Scraper', icon: Globe },
  { to: '/tailor', label: 'Tailor Resume', icon: Sparkles },
  { to: '/history', label: 'History', icon: History },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function Sidebar() {
  const { sidebarOpen, toggleSidebar } = useAppStore();
  const location = useLocation();

  const SidebarContent = () => (
    <div className="h-full flex flex-col">
      {/* Brand */}
      <div className="flex items-center gap-3 px-5 pt-6 pb-6">
        <div className="w-9 h-9 rounded-xl bg-primary flex items-center justify-center shadow-primary-glow shrink-0">
          <FileText className="w-5 h-5 text-white" />
        </div>
        <div>
          <p className="text-heading font-bold text-base tracking-tight">ResumeForge</p>
          <p className="text-muted text-xs">Pro Edition</p>
        </div>
      </div>

      {/* Divider */}
      <div className="h-px bg-border/60 mx-4 mb-4" />

      {/* Nav Items */}
      <nav className="flex-1 px-3 space-y-1">
        <p className="text-muted text-[10px] font-bold uppercase tracking-widest px-2 mb-2">Workspace</p>
        {navItems.map(({ to, label, icon: Icon }) => {
          const isActive = to === '/' ? location.pathname === '/' : location.pathname.startsWith(to);
          return (
            <NavLink key={to} to={to} onClick={() => sidebarOpen && toggleSidebar()}>
              <motion.div
                whileHover={{ x: 2 }}
                whileTap={{ scale: 0.98 }}
                className={`sidebar-link ${isActive ? 'sidebar-link-active' : 'sidebar-link-inactive'}`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span className="flex-1">{label}</span>
                {isActive && <ChevronRight className="w-3 h-3 opacity-60" />}
              </motion.div>
            </NavLink>
          );
        })}
      </nav>

      {/* Bottom hint */}
      <div className="p-4">
        <div className="rounded-2xl bg-primary-50 border border-secondary-200 p-4">
          <p className="text-primary-700 font-semibold text-xs mb-1">Pro Tip</p>
          <p className="text-body text-xs leading-relaxed">Complete your profile first for the best tailoring results.</p>
        </div>
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex flex-col w-64 bg-surface border-r border-border shrink-0 h-full fixed left-0 top-0 z-40">
        <SidebarContent />
      </aside>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {sidebarOpen && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-black/30 z-40 lg:hidden"
              onClick={toggleSidebar}
            />
            <motion.aside
              initial={{ x: -280 }}
              animate={{ x: 0 }}
              exit={{ x: -280 }}
              transition={{ type: 'spring', stiffness: 320, damping: 30 }}
              className="fixed left-0 top-0 h-full w-64 bg-surface border-r border-border z-50 lg:hidden"
            >
              <button
                onClick={toggleSidebar}
                className="absolute top-4 right-4 p-1.5 rounded-lg hover:bg-primary-50 text-muted"
              >
                <X className="w-4 h-4" />
              </button>
              <SidebarContent />
            </motion.aside>
          </>
        )}
      </AnimatePresence>
    </>
  );
}
