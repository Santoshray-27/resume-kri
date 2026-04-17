import { useState, useEffect } from 'react';
import { motion, AnimatePresence, type Variants } from 'framer-motion';
import { Plus, Download, Upload, Copy, Trash2, Zap, LayoutGrid } from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { Button } from '../components/UI';
import { uploadResume } from '../lib/api';
import { Loader2 } from 'lucide-react';

const pageVariants: Variants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.5, ease: "easeOut" } },
};

export default function ResumeManager() {
  const {
    resumes,
    currentResumeId,
    loadResumes,
    createResume,
    selectResume,
    deleteResume,
    duplicateResume,
  } = useAppStore();

  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newResumeName, setNewResumeName] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [isDragging, setIsDragging] = useState(false);

  useEffect(() => {
    loadResumes();
  }, [loadResumes]);

  const handleCreateResume = () => {
    if (!newResumeName.trim()) return;
    createResume(newResumeName.trim());
    setShowCreateModal(false);
    setNewResumeName('');
  };

  const exportResume = (resume: any) => {
    const dataStr = JSON.stringify(resume, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${resume.name.replace(/[^a-z0-9]/gi, '_')}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const exportAllResumes = () => {
    const dataStr = JSON.stringify(resumes, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `resumeforge_backup_${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const handleAIUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    await processResumeUpload(file);
    event.target.value = '';
  };

  const processResumeUpload = async (file: File) => {
    setIsUploading(true);
    try {
      const parsedResume = await uploadResume(file);
      // Backend already saved it to DB, but we need to refresh our local list
      loadResumes();
      selectResume(parsedResume.id);
      alert(`Successfully parsed ${file.name}!`);
    } catch (error: any) {
      console.error('Upload failed:', error);
      alert(`Failed to parse resume: ${error.response?.data?.detail || error.message}`);
    } finally {
      setIsUploading(false);
    }
  };

  const onDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const onDragLeave = () => {
    setIsDragging(false);
  };

  const onDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file && (file.name.endsWith('.pdf') || file.name.endsWith('.docx'))) {
      await processResumeUpload(file);
    } else {
      alert('Please upload a PDF or DOCX file.');
    }
  };

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="p-8 max-w-[1400px] mx-auto space-y-12">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
        <div className="space-y-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-primary/10 text-primary text-[10px] font-black uppercase tracking-widest border border-primary/10">
            <LayoutGrid className="w-3 h-3" /> Profile Vault v2.0
          </div>
          <h2 className="text-4xl font-black tracking-tight text-heading">My Resumes</h2>
          <p className="text-muted-foreground text-sm max-w-xl font-medium">
            Maintain multiple professional identities and historical versions of your profile.
          </p>
        </div>

        <div className="flex gap-3">
          <Button variant="outline" className="h-12 px-6 text-[10px] font-black uppercase tracking-widest" onClick={exportAllResumes}>
            <Download className="w-4 h-4 mr-2" /> Export Vault
          </Button>
          <label className="h-12 px-6 flex items-center justify-center rounded-xl border border-primary bg-primary/5 text-primary text-[10px] font-black uppercase tracking-widest cursor-pointer hover:bg-primary/10 transition-all shadow-lg shadow-primary/5">
            {isUploading ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <Zap className="w-4 h-4 mr-2" />}
            AI Parse
            <input type="file" accept=".pdf,.docx" onChange={handleAIUpload} className="hidden" disabled={isUploading} />
          </label>
          <Button className="h-12 px-8 text-[10px] font-black uppercase tracking-widest shadow-xl shadow-primary/20" onClick={() => setShowCreateModal(true)}>
            <Plus className="w-4 h-4 mr-2" /> New Identity
          </Button>
        </div>
      </div>

      {/* Drag & Drop Zone */}
      <div 
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onDrop={onDrop}
        className={`relative h-32 rounded-3xl border-2 border-dashed transition-all flex flex-col items-center justify-center gap-2 ${
          isDragging ? 'border-primary bg-primary/5 scale-[1.01]' : 'border-muted-foreground/20 bg-muted/5'
        }`}
      >
        <div className={`p-2 rounded-full ${isDragging ? 'bg-primary text-white' : 'bg-muted text-muted-foreground'}`}>
          <Upload className={`w-5 h-5 ${isDragging ? 'animate-bounce' : ''}`} />
        </div>
        <p className="text-xs font-bold text-muted-foreground uppercase tracking-widest">
          {isDragging ? 'Drop to Parse with AI' : 'Drag & Drop PDF or DOCX to Auto-Parse'}
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-8">
        <AnimatePresence>
          {resumes.map((r, i) => (
            <motion.div
              key={r.id}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: i * 0.05 }}
              whileHover={{ y: -5 }}
              className={`group bg-card rounded-3xl border-2 p-8 shadow-modern transition-all duration-300 ${
                currentResumeId === r.id ? 'border-primary' : 'border-transparent hover:border-primary/20'
              }`}
              onClick={() => selectResume(r.id)}
            >
              <div className="flex justify-between items-start mb-8">
                <div className="space-y-1">
                  <h3 className="text-lg font-black text-heading truncate max-w-[180px]">{r.name}</h3>
                  <p className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest">
                    {r.personalInfo.name || 'Anonymous User'}
                  </p>
                </div>
                {currentResumeId === r.id && (
                  <div className="bg-primary/10 text-primary p-2 rounded-xl">
                    <Zap className="w-4 h-4 fill-current" />
                  </div>
                )}
              </div>

              <div className="grid grid-cols-3 gap-2 mb-8">
                <div className="p-3 rounded-2xl bg-muted/30 text-center">
                  <p className="text-sm font-black text-heading">{r.experience.length}</p>
                  <p className="text-[8px] font-bold text-muted-foreground uppercase">Exp</p>
                </div>
                <div className="p-3 rounded-2xl bg-muted/30 text-center">
                  <p className="text-sm font-black text-heading">{r.skills.length}</p>
                  <p className="text-[8px] font-bold text-muted-foreground uppercase">Skills</p>
                </div>
                <div className="p-3 rounded-2xl bg-muted/30 text-center">
                  <p className="text-sm font-black text-heading">{r.projects.length}</p>
                  <p className="text-[8px] font-bold text-muted-foreground uppercase">Proj</p>
                </div>
              </div>

              <div className="flex items-center justify-between pt-6 border-t border-muted">
                <div className="flex gap-1">
                  <button onClick={(e) => { e.stopPropagation(); duplicateResume(r.id); }} className="p-2.5 rounded-xl hover:bg-muted text-muted-foreground transition-all">
                    <Copy className="w-4 h-4" />
                  </button>
                  <button onClick={(e) => { e.stopPropagation(); exportResume(r); }} className="p-2.5 rounded-xl hover:bg-muted text-muted-foreground transition-all">
                    <Download className="w-4 h-4" />
                  </button>
                  <button onClick={(e) => { e.stopPropagation(); deleteResume(r.id); }} className="p-2.5 rounded-xl hover:bg-destructive/10 hover:text-destructive text-muted-foreground transition-all">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
                <Button variant={currentResumeId === r.id ? 'primary' : 'ghost'} className="h-10 text-[9px] px-4 font-black uppercase tracking-widest">
                  {currentResumeId === r.id ? 'Active' : 'Select'}
                </Button>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      <AnimatePresence>
        {showCreateModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-6 bg-background/80 backdrop-blur-sm">
            <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} className="w-full max-w-md bg-card rounded-3xl border shadow-2xl p-10 space-y-8">
              <div className="space-y-2">
                <h3 className="text-2xl font-black text-heading">New Identity</h3>
                <p className="text-sm text-muted-foreground font-medium">Define a label for this resume profile.</p>
              </div>
              <div className="space-y-6">
                <input
                  autoFocus
                  className="input-modern"
                  placeholder="e.g. Frontend Engineer v2"
                  value={newResumeName}
                  onChange={e => setNewResumeName(e.target.value)}
                  onKeyPress={e => e.key === 'Enter' && handleCreateResume()}
                />
                <div className="flex gap-3">
                  <Button variant="outline" className="flex-1 h-12" onClick={() => setShowCreateModal(false)}>Cancel</Button>
                  <Button className="flex-1 h-12" onClick={handleCreateResume}>Create</Button>
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
