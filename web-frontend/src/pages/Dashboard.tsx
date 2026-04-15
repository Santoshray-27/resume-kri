// Dashboard Page - Profile Builder with Live Preview
import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { User, Briefcase, GraduationCap, Code2, FolderOpen, Plus, Trash2, Save, ChevronDown, ChevronUp } from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { SectionCard, FormField } from '../components/UI';
import ResumePreview from '../components/ResumePreview';
import type { Experience, Education, Project } from '../types/resume';

const pageVariants = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.35 } },
};

export default function Dashboard() {
  const { resume, setResume, markSaved } = useAppStore();
  const [previewHeight, setPreviewHeight] = useState<'collapsed' | 'expanded'>('expanded');
  const [openSections, setOpenSections] = useState({ personal: true, experience: true, education: true, skills: true, projects: false });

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

  // Education helpers
  const addEdu = () => {
    const blank: Education = { institution: '', degree: '', field: '', startDate: '', endDate: '', gpa: '', achievements: [] };
    setResume({ ...resume, education: [...resume.education, blank] });
  };
  const updateEdu = (index: number, field: keyof Education, value: string) => {
    const updated = resume.education.map((e, i) => i === index ? { ...e, [field]: value } : e);
    setResume({ ...resume, education: updated });
  };
  const removeEdu = (index: number) => setResume({ ...resume, education: resume.education.filter((_, i) => i !== index) });

  // Skills helper
  const flatSkills = Array.isArray(resume.skills) ? resume.skills : Object.values(resume.skills as Record<string, string[]>).flat();
  const setSkills = (raw: string) => setResume({ ...resume, skills: raw.split(',').map(s => s.trim()).filter(Boolean) });

  // Projects helpers
  const addProj = () => {
    const blank: Project = { name: '', description: '', technologies: [], highlights: [] };
    setResume({ ...resume, projects: [...resume.projects, blank] });
  };
  const updateProj = (index: number, field: keyof Project, value: string | string[]) => {
    const updated = resume.projects.map((p, i) => i === index ? { ...p, [field]: value } : p);
    setResume({ ...resume, projects: updated });
  };
  const removeProj = (index: number) => setResume({ ...resume, projects: resume.projects.filter((_, i) => i !== index) });

  const handleSave = () => markSaved();
  const toggle = (key: keyof typeof openSections) => setOpenSections(s => ({ ...s, [key]: !s[key] }));

  const SectionToggle = ({ sectionKey }: { sectionKey: keyof typeof openSections }) => (
    <button onClick={() => toggle(sectionKey)} className="absolute top-4 right-4 p-1.5 rounded-lg hover:bg-primary-50 text-muted transition-colors">
      {openSections[sectionKey] ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
    </button>
  );

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="p-4 md:p-6 xl:p-8">
      {/* Intro Banner */}
      <div className="mb-6 p-4 rounded-2xl bg-primary-500 text-white flex items-start justify-between gap-4 theme-light">
        <div>
          <p className="font-bold text-base">👋 Welcome to ResumeForge Pro</p>
          <p className="text-secondary-200 text-sm mt-0.5">Build your master profile here. Your data persists automatically.</p>
        </div>
        <motion.button 
          whileTap={{ scale: 0.96 }} 
          onClick={handleSave} 
          className="inline-flex items-center justify-center gap-2 px-5 py-2.5 bg-white/90 text-primary-700 font-semibold rounded-xl hover:bg-white active:scale-[0.98] transition-all duration-150 shrink-0 text-sm"
        >
          <Save className="w-4 h-4" /> Save Profile
        </motion.button>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-[1fr_380px] gap-6">
        {/* LEFT - Forms */}
        <div className="space-y-5">

          {/* Personal Info */}
          <div className="relative">
            <SectionCard title="Personal Information" icon={<User className="w-4 h-4" />}>
              <SectionToggle sectionKey="personal" />
              <AnimatePresence>
                {openSections.personal && (
                  <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}
                    className="overflow-hidden">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <FormField label="Full Name">
                        <input className="input-field" placeholder="John Doe" value={pi.name} onChange={e => setPersonal('name', e.target.value)} />
                      </FormField>
                      <FormField label="Email Address">
                        <input className="input-field" type="email" placeholder="john@example.com" value={pi.email} onChange={e => setPersonal('email', e.target.value)} />
                      </FormField>
                      <FormField label="Phone">
                        <input className="input-field" placeholder="+1 (555) 000-0000" value={pi.phone || ''} onChange={e => setPersonal('phone', e.target.value)} />
                      </FormField>
                      <FormField label="Location">
                        <input className="input-field" placeholder="City, Country" value={pi.location || ''} onChange={e => setPersonal('location', e.target.value)} />
                      </FormField>
                      <FormField label="LinkedIn URL">
                        <input className="input-field" placeholder="https://linkedin.com/in/..." value={pi.linkedin || ''} onChange={e => setPersonal('linkedin', e.target.value)} />
                      </FormField>
                      <FormField label="GitHub URL">
                        <input className="input-field" placeholder="https://github.com/..." value={pi.github || ''} onChange={e => setPersonal('github', e.target.value)} />
                      </FormField>
                      <div className="sm:col-span-2">
                        <FormField label="Professional Summary">
                          <textarea className="textarea-field" rows={3} placeholder="A senior engineer with 5+ years building..." value={pi.summary || ''} onChange={e => setPersonal('summary', e.target.value)} />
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
            <SectionCard title="Work Experience" icon={<Briefcase className="w-4 h-4" />}>
              <SectionToggle sectionKey="experience" />
              <AnimatePresence>
                {openSections.experience && (
                  <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="overflow-hidden">
                    <div className="space-y-5">
                      {resume.experience.map((exp, i) => (
                        <motion.div key={i} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }}
                          className="border border-border rounded-xl p-4 space-y-3 relative">
                          <button onClick={() => removeExp(i)} className="absolute top-3 right-3 p-1.5 rounded-lg hover:bg-accent-50 text-muted hover:text-accent-600 transition-colors">
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                            <FormField label="Company"><input className="input-field" value={exp.company} onChange={e => updateExp(i, 'company', e.target.value)} placeholder="Acme Inc." /></FormField>
                            <FormField label="Position"><input className="input-field" value={exp.position} onChange={e => updateExp(i, 'position', e.target.value)} placeholder="Senior Engineer" /></FormField>
                            <FormField label="Start Date"><input className="input-field" value={exp.startDate} onChange={e => updateExp(i, 'startDate', e.target.value)} placeholder="2021-06" /></FormField>
                            <FormField label="End Date"><input className="input-field" value={exp.endDate} onChange={e => updateExp(i, 'endDate', e.target.value)} placeholder="Present" /></FormField>
                          </div>
                          <FormField label="Bullet Points (one per line)">
                            <textarea className="textarea-field" rows={3} placeholder="• Led migration of monolith to microservices..." value={exp.description.join('\n')} onChange={e => updateExp(i, 'description', e.target.value.split('\n'))} />
                          </FormField>
                        </motion.div>
                      ))}
                      <button onClick={addExp} className="btn-ghost w-full border border-dashed border-secondary-300 py-3 rounded-xl text-sm">
                        <Plus className="w-4 h-4" /> Add Experience
                      </button>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </SectionCard>
          </div>

          {/* Education */}
          <div className="relative">
            <SectionCard title="Education" icon={<GraduationCap className="w-4 h-4" />}>
              <SectionToggle sectionKey="education" />
              <AnimatePresence>
                {openSections.education && (
                  <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="overflow-hidden">
                    <div className="space-y-4">
                      {resume.education.map((edu, i) => (
                        <motion.div key={i} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }}
                          className="border border-border rounded-xl p-4 space-y-3 relative">
                          <button onClick={() => removeEdu(i)} className="absolute top-3 right-3 p-1.5 rounded-lg hover:bg-accent-50 text-muted hover:text-accent-600 transition-colors"><Trash2 className="w-3.5 h-3.5" /></button>
                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                            <FormField label="Institution"><input className="input-field" value={edu.institution} onChange={e => updateEdu(i, 'institution', e.target.value)} placeholder="MIT" /></FormField>
                            <FormField label="Degree"><input className="input-field" value={edu.degree} onChange={e => updateEdu(i, 'degree', e.target.value)} placeholder="B.Sc. Computer Science" /></FormField>
                            <FormField label="Start Date"><input className="input-field" value={edu.startDate} onChange={e => updateEdu(i, 'startDate', e.target.value)} placeholder="2017" /></FormField>
                            <FormField label="End Date"><input className="input-field" value={edu.endDate} onChange={e => updateEdu(i, 'endDate', e.target.value)} placeholder="2021" /></FormField>
                          </div>
                        </motion.div>
                      ))}
                      <button onClick={addEdu} className="btn-ghost w-full border border-dashed border-secondary-300 py-3 rounded-xl text-sm">
                        <Plus className="w-4 h-4" /> Add Education
                      </button>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </SectionCard>
          </div>

          {/* Skills */}
          <div className="relative">
            <SectionCard title="Skills" icon={<Code2 className="w-4 h-4" />}>
              <SectionToggle sectionKey="skills" />
              <AnimatePresence>
                {openSections.skills && (
                  <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="overflow-hidden">
                    <FormField label="Skills (comma separated)">
                      <textarea className="textarea-field" rows={3} placeholder="React, TypeScript, Node.js, PostgreSQL, Docker..." value={flatSkills.join(', ')} onChange={e => setSkills(e.target.value)} />
                    </FormField>
                    {flatSkills.length > 0 && (
                      <div className="flex flex-wrap gap-2 mt-3">
                        {flatSkills.map((s, i) => <span key={i} className="chip-matched">{s}</span>)}
                      </div>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>
            </SectionCard>
          </div>

          {/* Projects */}
          <div className="relative">
            <SectionCard title="Projects" icon={<FolderOpen className="w-4 h-4" />}>
              <SectionToggle sectionKey="projects" />
              <AnimatePresence>
                {openSections.projects && (
                  <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="overflow-hidden">
                    <div className="space-y-4">
                      {resume.projects.map((proj, i) => (
                        <motion.div key={i} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }}
                          className="border border-border rounded-xl p-4 space-y-3 relative">
                          <button onClick={() => removeProj(i)} className="absolute top-3 right-3 p-1.5 rounded-lg hover:bg-accent-50 text-muted hover:text-accent-600 transition-colors"><Trash2 className="w-3.5 h-3.5" /></button>
                          <FormField label="Project Name"><input className="input-field" value={proj.name} onChange={e => updateProj(i, 'name', e.target.value)} placeholder="ResumeForge AI" /></FormField>
                          <FormField label="Description"><textarea className="textarea-field" rows={2} value={proj.description} onChange={e => updateProj(i, 'description', e.target.value)} placeholder="An AI-powered resume tailoring tool..." /></FormField>
                          <FormField label="Technologies (comma separated)"><input className="input-field" value={proj.technologies.join(', ')} onChange={e => updateProj(i, 'technologies', e.target.value.split(',').map(s => s.trim()))} placeholder="React, FastAPI, Gemini" /></FormField>
                        </motion.div>
                      ))}
                      <button onClick={addProj} className="btn-ghost w-full border border-dashed border-secondary-300 py-3 rounded-xl text-sm">
                        <Plus className="w-4 h-4" /> Add Project
                      </button>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </SectionCard>
          </div>
        </div>

        {/* RIGHT - Live Preview */}
        <div className="hidden xl:block theme-light">
          <div className="sticky top-20">
            <div className="flex items-center justify-between mb-3 px-1">
              <p className="text-xs font-bold text-primary-600 uppercase tracking-wider">Live Preview</p>
              <button onClick={() => setPreviewHeight(h => h === 'expanded' ? 'collapsed' : 'expanded')} className="text-xs text-muted hover:text-primary-600 transition-colors">
                {previewHeight === 'expanded' ? 'Collapse' : 'Expand'}
              </button>
            </div>
            <div className={`transition-all duration-300 overflow-hidden ${previewHeight === 'expanded' ? 'max-h-[800px]' : 'max-h-48'} overflow-y-auto bg-surface rounded-2xl`}>
              <ResumePreview resume={resume} />
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  );
}
