import { useEffect } from 'react';
import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import { useAppStore } from './store/appStore';
import Sidebar from './components/Sidebar';
import Topbar from './components/Topbar';
import Dashboard from './pages/Dashboard';
import Tailor from './pages/Tailor';
import History from './pages/History';
import ResumeManager from './pages/ResumeManager';
import JobScraper from './pages/JobScraper';
import Settings from './pages/Settings';

const pageTitles: Record<string, string> = {
  '/': 'Dashboard',
  '/tailor': 'Tailor Resume',
  '/history': 'History',
  '/resumes': 'Resume Manager',
  '/scraper': 'Job Scraper',
  '/settings': 'Settings',
};

function AppInner() {
  const location = useLocation();
  const { settings } = useAppStore();
  const title = pageTitles[location.pathname] ?? 'ResumeForge Pro';

  useEffect(() => {
    if (settings.darkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [settings.darkMode]);

  return (
    <div className="min-h-screen bg-background flex">
      <Sidebar />
      <div className="flex-1 min-w-0 lg:ml-64 flex flex-col">
        <Topbar title={title} />
        <main className="flex-1">
          <AnimatePresence mode="wait">
            <Routes location={location} key={location.pathname}>
              <Route path="/" element={<Dashboard />} />
              <Route path="/tailor" element={<Tailor />} />
              <Route path="/history" element={<History />} />
              <Route path="/resumes" element={<ResumeManager />} />
              <Route path="/scraper" element={<JobScraper />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppInner />
    </BrowserRouter>
  );
}
