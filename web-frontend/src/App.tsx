import { useEffect } from 'react';
import { BrowserRouter, Routes, Route, useLocation, Navigate } from 'react-router-dom';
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
import Login from './pages/Login';
import Register from './pages/Register';

const pageTitles: Record<string, string> = {
  '/': 'Dashboard',
  '/tailor': 'Tailor Resume',
  '/history': 'History',
  '/resumes': 'Resume Manager',
  '/scraper': 'Job Scraper',
  '/settings': 'Settings',
};

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAppStore((state) => state.auth.isAuthenticated);
  const location = useLocation();

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <>{children}</>;
}

function AppInner() {
  const location = useLocation();
  const { settings } = useAppStore();
  const title = pageTitles[location.pathname] ?? 'ResumeForge Pro';

  const isAuthPage = location.pathname === '/login' || location.pathname === '/register';

  useEffect(() => {
    if (settings.darkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [settings.darkMode]);

  if (isAuthPage) {
    return (
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
        </Routes>
      </AnimatePresence>
    );
  }

  return (
    <div className="min-h-screen bg-background flex">
      <Sidebar />
      <div className="flex-1 min-w-0 lg:ml-64 flex flex-col">
        <Topbar title={title} />
        <main className="flex-1">
          <AnimatePresence mode="wait">
            <Routes location={location} key={location.pathname}>
              <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
              <Route path="/tailor" element={<ProtectedRoute><Tailor /></ProtectedRoute>} />
              <Route path="/history" element={<ProtectedRoute><History /></ProtectedRoute>} />
              <Route path="/resumes" element={<ProtectedRoute><ResumeManager /></ProtectedRoute>} />
              <Route path="/scraper" element={<ProtectedRoute><JobScraper /></ProtectedRoute>} />
              <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />
              <Route path="*" element={<Navigate to="/" replace />} />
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
