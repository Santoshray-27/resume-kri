import { useState } from 'react';
import { motion, AnimatePresence, type Variants } from 'framer-motion';
import {
  User,
  Briefcase,
  Code2,
  Plus,
  Trash2,
  Save,
  ChevronDown,
  ChevronUp,
  Sparkles,
  CheckCircle2,
  FileCheck
} from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { SectionCard, FormField, Button, MetricCard } from '../components/UI';
import ResumePreview from '../components/ResumePreview';
import type { Experience } from '../types/resume';

const pageVariants: Variants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.5, ease: "easeOut" } },
};

export default function Dashboard() {
  const { resume, setResume, markSaved } = useAppStore();
  const [openSections, setOpenSections] = useState({
    personal: true,
    experience: true,
    skills: true,
  });

  const pi = resume.personalInfo;
  const setPersonal = (key: string, value: string) => setResume({ ...resume, personalInfo: { ...pi, [key]: value } });

  // Experience helpers
  const addExp = () => {
    const blank: Experience = { company: '', position: '', location: '', startDate: '', endDate: '', description: [''] };
    setResume({ ...resume, experience: [...resume.experience, blank] });
  };
  const updateExp = (index: number, field: keyof Experience, value: string | string[]) => {
    const updated = resume.experience.map((e, i) => i === index ? { ...e, [field]: value } : e);
    setResume({ ...resume, experience: updated });
  };
  const removeExp = (index: number) => setResume({ ...resume, experience: resume.experience.filter((_, i) => i !== index) });

  // Skills helper
  const flatSkills = Array.isArray(resume.skills) ? resume.skills : Object.values(resume.skills as Record<string, string[]>).flat();
  const setSkills = (raw: string) => setResume({ ...resume, skills: raw.split(',').map(s => s.trim()).filter(Boolean) });

  const handleSave = () => markSaved();
  const toggle = (key: keyof typeof openSections) => setOpenSections(s => ({ ...s, [key]: !s[key] }));

  const SectionToggle = ({ sectionKey }: { sectionKey: keyof typeof openSections }) => (
    <button onClick={() => toggle(sectionKey)} className="absolute top-6 right-6 p-2 rounded-xl hover:bg-muted transition-all active:scale-90">
      {openSections[sectionKey] ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
    </button>
  );

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="p-8 max-w-[1600px] mx-auto">
      {/* Header Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
        <MetricCard
          label="Profile Completion"
          value="85%"
          icon={<FileCheck className="w-5 h-5" />}
          trend="+12% this week"
        />
        <MetricCard
          label="Target ATS Score"
          value="92"
          icon={<Sparkles className="w-5 h-5" />}
          color="secondary"
        />
        <div className="bg-primary p-6 rounded-2xl shadow-lg shadow-primary/20 flex flex-col justify-between relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-8 -mr-4 -mt-4 opacity-10">
            <CheckCircle2 className="text-white w-24 h-24" />
          </div>
          <p className="text-[11px] font-bold uppercase tracking-[0.1em] text-white/70 relative z-10">
            Current Status
          </p>
          <div className="flex items-end justify-between relative z-10">
            <p className="text-2xl font-black text-white">All Synced</p>
            <Button onClick={handleSave} variant="secondary" className="px-4 py-2 text-xs bg-white text-primary hover:bg-white/90">
              <Save className="w-4 h-4 mr-2" /> Save Profile
            </Button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-[1fr_400px] gap-10 items-start">
        {/* LEFT - Form Sections */}
        <div className="space-y-8">
          {/* Personal Information */}
          <div className="relative">
            <SectionCard title="Personal Information" icon={<User className="w-5 h-5" />}>
              <SectionToggle sectionKey="personal" />
              <AnimatePresence initial={false}>
                {openSections.personal && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.3 }}
                    className="overflow-hidden"
                  >
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 pt-2">
                      <FormField label="Full Name">
                        <input className="input-modern" placeholder="John Doe" value={pi.name} onChange={e => setPersonal('name', e.target.value)} />
                      </FormField>
                      <FormField label="Email Address">
                        <input className="input-modern" type="email" placeholder="john@example.com" value={pi.email} onChange={e => setPersonal('email', e.target.value)} />
                      </FormField>
                      <FormField label="Phone">
                        <input className="input-modern" placeholder="+1 (555) 000-0000" value={pi.phone || ''} onChange={e => setPersonal('phone', e.target.value)} />
                      </FormField>
                      <FormField label="Location">
                        <input className="input-modern" placeholder="City, Country" value={pi.location || ''} onChange={e => setPersonal('location', e.target.value)} />
                      </FormField>
                      <div className="sm:col-span-2">
                        <FormField label="Professional Summary">
                          <textarea
                            className="input-modern min-h-[120px] py-3 resize-none"
                            placeholder="A senior engineer with 5+ years building..."
                            value={pi.summary || ''}
                            onChange={e => setPersonal('summary', e.target.value)}
                          />
                        </FormField>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </SectionCard>
          </div>

          {/* Experience */}
          <div className="relative">
            <SectionCard title="Work Experience" icon={<Briefcase className="w-5 h-5" />}>
              <SectionToggle sectionKey="experience" />
              <AnimatePresence initial={false}>
                {openSections.experience && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.3 }}
                    className="overflow-hidden"
                  >
                    <div className="space-y-6 pt-2">
                      {resume.experience.map((exp, i) => (
                        <motion.div
                          key={i}
                          initial={{ opacity: 0, x: -10 }}
                          animate={{ opacity: 1, x: 0 }}
                          className="group border border-border/60 rounded-2xl p-6 space-y-4 relative bg-muted/10 hover:bg-muted/20 transition-all"
                        >
                          <button
                            onClick={() => removeExp(i)}
                            className="absolute top-4 right-4 p-2 rounded-xl hover:bg-destructive/10 text-muted-foreground hover:text-destructive transition-all active:scale-90"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                            <FormField label="Company"><input className="input-modern" value={exp.company} onChange={e => updateExp(i, 'company', e.target.value)} placeholder="Acme Inc." /></FormField>
                            <FormField label="Position"><input className="input-modern" value={exp.position} onChange={e => updateExp(i, 'position', e.target.value)} placeholder="Senior Engineer" /></FormField>
                            <FormField label="Start Date"><input className="input-modern" value={exp.startDate} onChange={e => updateExp(i, 'startDate', e.target.value)} placeholder="2021-06" /></FormField>
                            <FormField label="End Date"><input className="input-modern" value={exp.endDate} onChange={e => updateExp(i, 'endDate', e.target.value)} placeholder="Present" /></FormField>
                          </div>
                          <FormField label="Key Achievements">
                            <textarea
                              className="input-modern min-h-[100px] py-3 resize-none"
                              placeholder="• Led migration of monolith to microservices..."
                              value={exp.description.join('\n')}
                              onChange={e => updateExp(i, 'description', e.target.value.split('\n'))}
                            />
                          </FormField>
                        </motion.div>
                      ))}
                      <Button onClick={addExp} variant="outline" className="w-full border-dashed py-6 group">
                        <Plus className="w-4 h-4 mr-2 group-hover:rotate-90 transition-transform" /> Add Work Experience
                      </Button>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </SectionCard>
          </div>

          {/* Skills */}
          <div className="relative">
            <SectionCard title="Skills & Expertise" icon={<Code2 className="w-5 h-5" />}>
              <SectionToggle sectionKey="skills" />
              <AnimatePresence initial={false}>
                {openSections.skills && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="overflow-hidden"
                  >
                    <div className="pt-2">
                      <FormField label="Skills (comma separated)">
                        <textarea
                          className="input-modern min-h-[100px] py-3 resize-none"
                          placeholder="React, TypeScript, Node.js, PostgreSQL, Docker..."
                          value={flatSkills.join(', ')}
                          onChange={e => setSkills(e.target.value)}
                        />
                      </FormField>
                      {flatSkills.length > 0 && (
                        <div className="flex flex-wrap gap-2 mt-6">
                          {flatSkills.map((s, i) => (
                            <motion.span
                              key={i}
                              initial={{ opacity: 0, scale: 0.8 }}
                              animate={{ opacity: 1, scale: 1 }}
                              className="px-3 py-1.5 rounded-lg bg-secondary/10 text-secondary-foreground text-xs font-bold border border-secondary/20 shadow-sm"
                            >
                              {s}
                            </motion.span>
                          ))}
                        </div>
                      )}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </SectionCard>
          </div>
        </div>

        {/* RIGHT - Premium Live Preview */}
        <div className="hidden xl:block sticky top-28">
          <div className="flex items-center justify-between mb-4 px-2">
            <h3 className="text-xs font-black text-primary uppercase tracking-[0.2em]">Real-time Preview</h3>
            <span className="flex items-center gap-2 text-[10px] font-bold text-muted-foreground uppercase tracking-widest">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              Auto-saving enabled
            </span>
          </div>
          <div className="rounded-3xl border shadow-2xl shadow-foreground/5 bg-white overflow-hidden max-h-[calc(100vh-200px)] overflow-y-auto theme-light">
            <ResumePreview resume={resume} />
          </div>
        </div>
      </div>
    </motion.div>
  );
}
