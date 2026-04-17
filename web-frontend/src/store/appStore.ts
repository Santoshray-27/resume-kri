import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { Resume, TailorResponse } from '../types/resume';
import type { AuthState } from '../types/auth';
import { getResumes, deleteResumeRemote } from '../lib/api';

interface AppState {
  // Auth
  auth: AuthState;
  setAuth: (auth: AuthState) => void;
  logout: () => void;

  // Profile
  resume: Resume;
  savedAt: string | null;
  isSaved: boolean;
  setResume: (resume: Resume) => void;
  updatePersonalInfo: (info: Partial<Resume['personalInfo']>) => void;
  markSaved: () => void;
  markUnsaved: () => void;

  // Multiple Resumes (Extension Feature)
  resumes: ResumeProfile[];
  currentResumeId: string | null;
  loadResumes: () => void;
  saveResumes: () => void;
  createResume: (name: string) => void;
  selectResume: (id: string) => void;
  updateCurrentResume: () => void;
  deleteResume: (id: string) => void;
  duplicateResume: (id: string) => void;

  // Tailor
  jobDescription: string;
  targetRole: string;
  tailorResult: TailorResponse | null;
  setJobDescription: (jd: string) => void;
  setTargetRole: (role: string) => void;
  setTailorResult: (result: TailorResponse | null) => void;

  // History
  history: HistoryEntry[];
  addToHistory: (entry: HistoryEntry) => void;
  removeFromHistory: (id: string) => void;

  // Settings
  settings: AppSettings;
  updateSettings: (settings: Partial<AppSettings>) => void;
  toggleDarkMode: () => void;

  // UI
  sidebarOpen: boolean;
  toggleSidebar: () => void;
}

export interface ResumeProfile extends Omit<Resume, "createdAt" | "updatedAt"> {
  id: string;
  name: string;
  createdAt: string;
  updatedAt: string;
}

export interface AppSettings {
  apiUrl: string;
  darkMode: boolean;
  autoSave: boolean;
  maxHistoryItems: number;
}

export interface HistoryEntry {
  id: string;
  title: string;
  role: string;
  atsScore: number;
  createdAt: string;
  result: TailorResponse;
}

const defaultResume: Resume = {
  id: crypto.randomUUID(),
  name: "My Resume",
  personalInfo: {
    name: "",
    email: "",
    phone: "",
    location: "",
    linkedin: "",
    github: "",
    website: "",
    summary: "",
  },
  education: [],
  experience: [],
  skills: [],
  projects: [],
  certifications: [],
};

const defaultSettings: AppSettings = {
  apiUrl: 'http://localhost:8000',
  darkMode: false,
  autoSave: true,
  maxHistoryItems: 20,
};

export const useAppStore = create<AppState>()(
  persist(
    (set, get) => ({
      // Auth
      auth: {
        user: null,
        token: null,
        isAuthenticated: false,
      },
      setAuth: (auth) => set({ auth }),
      logout: () => set({
        auth: { user: null, token: null, isAuthenticated: false },
        resume: defaultResume,
        resumes: [],
        currentResumeId: null,
        history: [],
      }),

      resume: defaultResume,
      savedAt: null,
      isSaved: true,
      setResume: (resume) => set({ resume, isSaved: false }),
      updatePersonalInfo: (info) =>
        set((s) => ({
          resume: { ...s.resume, personalInfo: { ...s.resume.personalInfo, ...info } },
          isSaved: false,
        })),
      markSaved: () => set({ isSaved: true, savedAt: new Date().toLocaleTimeString() }),
      markUnsaved: () => set({ isSaved: false }),

      // Multiple Resumes
      resumes: [],
      currentResumeId: null,
      loadResumes: async () => {
        // First load from backend if authenticated
        const { auth } = get();
        if (auth.isAuthenticated) {
          try {
            const remoteResumes = await getResumes();
            if (remoteResumes.length > 0) {
              set({ resumes: remoteResumes });
              if (!get().currentResumeId) {
                set({ currentResumeId: remoteResumes[0].id, resume: remoteResumes[0] });
              }
              return;
            }
          } catch (e) {
            console.error('Failed to load resumes from backend:', e);
          }
        }

        // Fallback to local storage
        const saved = localStorage.getItem('resumeforge-resumes');
        if (saved) {
          try {
            const parsed = JSON.parse(saved);
            set({ resumes: parsed });
            // Set current resume if available
            if (parsed.length > 0 && !get().currentResumeId) {
              set({ currentResumeId: parsed[0].id, resume: parsed[0] });
            }
          } catch (e) {
            console.error('Failed to load resumes:', e);
          }
        }
      },
      saveResumes: () => {
        const { resumes } = get();
        localStorage.setItem('resumeforge-resumes', JSON.stringify(resumes));
      },
      createResume: (name) => {
        const newResume: ResumeProfile = {
          ...defaultResume,
          id: crypto.randomUUID(),
          name,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString(),
        };
        set((s) => ({
          resumes: [...s.resumes, newResume],
          currentResumeId: newResume.id,
          resume: newResume,
        }));
        get().saveResumes();
      },
      selectResume: (id) => {
        const { resumes } = get();
        const selected = resumes.find(r => r.id === id);
        if (selected) {
          set({ currentResumeId: id, resume: selected });
        }
      },
      updateCurrentResume: () => {
        const { currentResumeId, resume, resumes } = get();
        if (currentResumeId) {
          const updated = resumes.map(r =>
            r.id === currentResumeId
              ? { ...resume, id: r.id, name: r.name, updatedAt: new Date().toISOString(), createdAt: r.createdAt }
              : r
          );
          set({ resumes: updated });
          get().saveResumes();
        }
      },
      deleteResume: async (id) => {
        const { resumes, currentResumeId, auth } = get();
        if (resumes.length <= 1) return; // Don't delete last resume

        // Delete from backend if authenticated
        if (auth.isAuthenticated) {
          try {
            await deleteResumeRemote(id);
          } catch (e) {
            console.error('Failed to delete resume from backend:', e);
          }
        }

        const updated = resumes.filter(r => r.id !== id);
        set({ resumes: updated });

        if (currentResumeId === id) {
          const next = updated[0];
          set({ currentResumeId: next.id, resume: next });
        }
        get().saveResumes();
      },
      duplicateResume: (id) => {
        const { resumes } = get();
        const original = resumes.find(r => r.id === id);
        if (original) {
          const duplicated: ResumeProfile = {
            ...original,
            id: crypto.randomUUID(),
            name: `${original.name} (Copy)`,
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString(),
          };
          set((s) => ({ resumes: [...s.resumes, duplicated] }));
          get().saveResumes();
        }
      },

      jobDescription: "",
      targetRole: "",
      tailorResult: null,
      setJobDescription: (jd) => set({ jobDescription: jd }),
      setTargetRole: (role) => set({ targetRole: role }),
      setTailorResult: (result) => set({ tailorResult: result }),

      history: [],
      addToHistory: (entry) => set((s) => ({ history: [entry, ...s.history].slice(0, s.settings.maxHistoryItems) })),
      removeFromHistory: (id) => set((s) => ({ history: s.history.filter(e => e.id !== id) })),

      // Settings
      settings: defaultSettings,
      updateSettings: (newSettings) => set((s) => ({
        settings: { ...s.settings, ...newSettings }
      })),
      toggleDarkMode: () => set((s) => ({
        settings: { ...s.settings, darkMode: !s.settings.darkMode }
      })),

      sidebarOpen: false,
      toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
    }),
    {
      name: 'resumeforge-store',
      partialize: (state) => ({
        auth: state.auth,
        resume: state.resume,
        jobDescription: state.jobDescription,
        targetRole: state.targetRole,
        tailorResult: state.tailorResult,
        history: state.history,
        settings: state.settings,
        sidebarOpen: state.sidebarOpen,
      }),
    }
  )
);

// Profile completion helper
export function getProfileCompletion(resume: Resume): number {
  let score = 0;
  if (resume.personalInfo.name) score += 15;
  if (resume.personalInfo.email) score += 10;
  if (resume.personalInfo.summary) score += 15;
  if (resume.experience.length > 0) score += 25;
  if (resume.education.length > 0) score += 15;
  const skills = Array.isArray(resume.skills) ? resume.skills : Object.values(resume.skills).flat();
  if (skills.length > 0) score += 10;
  if (resume.projects.length > 0) score += 10;
  return Math.min(score, 100);
}
