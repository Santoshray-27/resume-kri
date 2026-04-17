// Tailor Resume Page
import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Sparkles, Loader2, FileDown, AlertCircle, CheckCircle2, XCircle, Lightbulb, ArrowRight } from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { tailorResume, generatePdf, generateDocx, downloadBlob } from '../lib/api';
import ATSScore from '../components/ATSScore';
import { Chip, SuggestionCard, StatusBanner, Skeleton } from '../components/UI';

const pageVariants = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.35 } },
};

type LoadState = 'idle' | 'loading' | 'done' | 'error';

export default function Tailor() {
  const { resume, jobDescription, targetRole, tailorResult, setJobDescription, setTargetRole, setTailorResult, addToHistory } = useAppStore();
  const [loadState, setLoadState] = useState<LoadState>('idle');
  const [errorMsg, setErrorMsg] = useState('');
  const [downloading, setDownloading] = useState<'pdf' | 'docx' | null>(null);

  const hasNameAndEmail = !!(resume.personalInfo.name?.trim() && resume.personalInfo.email?.trim());
  const canTailor = jobDescription.trim().length >= 50 && hasNameAndEmail;
  const hasExperience = resume.experience.length > 0;
  const hasSkills = Array.isArray(resume.skills)
    ? resume.skills.length > 0
    : Object.keys(resume.skills).length > 0;

  const handleTailor = async () => {
    if (!canTailor) return;
    setLoadState('loading');
    setTailorResult(null);
    setErrorMsg('');
    try {
      const result = await tailorResume({ resume, jobDescription, targetRole });
      setTailorResult(result);
      addToHistory({
        id: crypto.randomUUID(),
        title: targetRole || 'Untitled Tailor Run',
        role: targetRole,
        atsScore: result.atsScore,
        createdAt: new Date().toISOString(),
        result,
      });
      setLoadState('done');
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to connect to the backend. Ensure the FastAPI server is running on port 8000.';
      setErrorMsg(msg);
      setLoadState('error');
    }
  };

  const handleDownload = async (type: 'pdf' | 'docx') => {
    if (!tailorResult) return;
    setDownloading(type);
    try {
      const candidateName = (tailorResult.tailoredResume.personalInfo.name || 'Resume').replace(/\s+/g, '_');
      const filename = `${candidateName}_Tailored_${targetRole ? targetRole.replace(/\s+/g, '_') + '_' : ''}Resume.${type}`;
      const blob = type === 'pdf'
        ? await generatePdf(tailorResult.tailoredResume)
        : await generateDocx(tailorResult.tailoredResume);
      downloadBlob(blob, filename);
    } catch (err) {
      const msg = err instanceof Error ? err.message : `Failed to generate ${type.toUpperCase()}.`;
      setErrorMsg(msg);
    } finally {
      setDownloading(null);
    }
  };

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="p-4 md:p-6 xl:p-8 max-w-7xl">
      {/* Header */}
      <div className="mb-7">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-secondary-100 text-secondary-800 text-xs font-semibold border border-secondary-300 mb-3">
          <Sparkles className="w-3 h-3" /> AI-Powered ATS Optimization
        </div>
        <h2 className="text-heading text-2xl font-black tracking-tight">Tailor Your Resume</h2>
        <p className="text-body text-sm mt-1 max-w-xl">Paste a job description. Our AI analyzes it and rewrites your resume to maximize compatibility without fabricating experience.</p>
      </div>

      {/* How it works pills */}
      <div className="flex flex-wrap items-center gap-1.5 mb-8">
        {[
          '1. Build Profile',
          '2. Paste Job Description',
          '3. AI Tailors Resume',
          '4. Review ATS Score',
          '5. Download'
        ].map((step, i) => {
          let isActive = false;
          let isCompleted = false;

          const step0Done = hasExperience && hasSkills;
          const step1Done = canTailor;
          const step2Done = tailorResult !== null && loadState === 'done';
          const step3Done = tailorResult !== null;

          if (i === 0) {
            isActive = !step0Done;
            isCompleted = step0Done;
          } else if (i === 1) {
            isActive = step0Done && !step1Done;
            isCompleted = step0Done && step1Done;
          } else if (i === 2) {
            isActive = loadState === 'loading';
            isCompleted = step2Done;
          } else if (i === 3) {
            isActive = step2Done && !downloading;
            isCompleted = step2Done;
          } else if (i === 4) {
            isActive = step3Done && (downloading !== null);
            isCompleted = false; // Stay active during download
          }

          // Special case: if we have a result, we are generally on step 4 or 5
          if (tailorResult && i < 3) isCompleted = true;
          if (tailorResult && i === 3 && downloading === null) isActive = true;

          return (
            <div key={i} className="flex items-center gap-1.5 font-[Inter]">
              <span className={`px-3 py-1 rounded-full border text-xs font-semibold transition-all duration-300 ${
                isActive 
                  ? 'bg-primary-500 text-white border-primary-500 shadow-primary-glow scale-105' 
                  : isCompleted 
                    ? 'bg-secondary-500 text-white border-secondary-500' 
                    : 'bg-surface text-muted border-border'
              }`}>
                {step}
              </span>
              {i < 4 && <ArrowRight className={`w-3 h-3 ${isCompleted ? 'text-secondary-500' : 'text-muted'}`} />}
            </div>
          );
        })}
      </div>

      {/* Main Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* LEFT — Input Pane */}
        <div className="space-y-4">
          <div className="card">
            <h3 className="section-title mb-1">Target Role</h3>
            <p className="text-xs text-muted mb-3">Optional — helps the AI optimize for the right seniority level.</p>
            <input
              className="input-field"
              placeholder="e.g. Senior Backend Engineer"
              value={targetRole}
              onChange={e => setTargetRole(e.target.value)}
            />
          </div>

          <div className="card">
            <div className="flex items-center justify-between mb-1">
              <h3 className="section-title">Job Description</h3>
              <span className={`text-xs font-medium ${jobDescription.length >= 50 ? 'text-secondary-600' : 'text-muted'}`}>
                {jobDescription.length} chars {jobDescription.length < 50 && `(min 50)`}
              </span>
            </div>
            <p className="text-xs text-muted mb-3">Copy-paste the full job description from LinkedIn, Indeed, or any job board.</p>
            <textarea
              className="textarea-field font-mono text-xs leading-relaxed"
              rows={14}
              placeholder="Paste the full job description here...

Example:
We are looking for a Senior Backend Engineer to join our team. The ideal candidate has 4+ years of experience with Python, FastAPI, PostgreSQL, and AWS..."
              value={jobDescription}
              onChange={e => setJobDescription(e.target.value)}
            />
          </div>

          {/* Status banner */}
          <AnimatePresence>
            {loadState === 'error' && (
              <StatusBanner type="error" message={errorMsg} />
            )}
            {!hasNameAndEmail && (
              <StatusBanner type="error" message="Missing Profile Info: Please add your Name and Email in the Dashboard before tailoring." />
            )}
            {!canTailor && jobDescription.length > 0 && jobDescription.length < 50 && (
              <StatusBanner type="loading" message="Job description is too short (minimum 50 characters)." />
            )}
          </AnimatePresence>

          {/* Soft warnings for incomplete profile */}
          {canTailor && (!hasExperience || !hasSkills) && (
            <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-700 flex items-start gap-2">
              <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
              <span>
                <strong>Tip: </strong>
                {!hasExperience && !hasSkills
                  ? 'Add work experience and skills in your Dashboard for a better tailored result.'
                  : !hasExperience
                    ? 'Add work experience in your Dashboard for a richer tailoring output.'
                    : 'Add skills in your Dashboard to improve keyword matching.'}
              </span>
            </div>
          )}

          {/* Primary CTA */}
          <motion.button
            onClick={handleTailor}
            disabled={!canTailor || loadState === 'loading'}
            whileHover={canTailor ? { scale: 1.01, y: -1 } : {}}
            whileTap={canTailor ? { scale: 0.98 } : {}}
            className="btn-primary w-full h-13 text-base py-3.5 shadow-[0_8px_30px_rgba(44,104,123,0.35)]"
          >
            {loadState === 'loading' ? (
              <><Loader2 className="w-5 h-5 animate-spin" /> Analyzing & Tailoring...</>
            ) : (
              <><Sparkles className="w-5 h-5" /> Tailor Resume with AI</>
            )}
          </motion.button>
        </div>

        {/* RIGHT — Results Pane */}
        <div>
          <AnimatePresence mode="wait">
            {loadState === 'idle' && !tailorResult && (
              <motion.div key="idle" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                className="h-full min-h-[480px] border-2 border-dashed border-secondary-200 rounded-2xl flex flex-col items-center justify-center gap-4 p-8 text-center">
                <div className="w-16 h-16 rounded-2xl bg-primary-50 flex items-center justify-center">
                  <Sparkles className="w-7 h-7 text-primary-400" />
                </div>
                <div>
                  <p className="font-semibold text-heading">Your results will appear here</p>
                  <p className="text-sm text-muted mt-1 max-w-xs">Paste a job description and click "Tailor Resume" to start.</p>
                </div>
              </motion.div>
            )}

            {loadState === 'loading' && (
              <motion.div key="loading" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="space-y-4">
                <div className="card flex items-center justify-center py-10 gap-4">
                  <div className="relative w-20 h-20">
                    <Skeleton className="w-20 h-20 rounded-full" />
                    <div className="absolute inset-0 flex items-center justify-center">
                      <Loader2 className="w-7 h-7 text-primary-400 animate-spin" />
                    </div>
                  </div>
                  <div className="space-y-2">
                    <Skeleton className="h-4 w-48" />
                    <Skeleton className="h-3 w-36" />
                    <Skeleton className="h-3 w-40" />
                  </div>
                </div>
                <div className="card space-y-3">
                  <Skeleton className="h-4 w-32" />
                  <div className="flex flex-wrap gap-2">{Array(6).fill(0).map((_, i) => <Skeleton key={i} className="h-7 w-20 rounded-full" />)}</div>
                </div>
              </motion.div>
            )}

            {(loadState === 'done' || tailorResult) && tailorResult && (
              <motion.div key="done" initial={{ opacity: 0, x: 16 }} animate={{ opacity: 1, x: 0 }} className="space-y-5">
                {/* ATS Score Card */}
                <div className="card flex flex-col sm:flex-row items-center gap-6">
                  <ATSScore score={tailorResult.atsScore} />
                  <div className="flex-1 space-y-3 w-full">
                    <div className="flex items-center gap-2 text-sm font-bold text-heading">
                      <CheckCircle2 className="w-4 h-4 text-secondary-600" /> Analysis Complete
                    </div>
                    <p className="text-xs text-body">
                      {tailorResult.atsScore >= 80
                        ? "Excellent! Your resume is well-optimized for this role. Ready to submit!"
                        : tailorResult.atsScore >= 60
                          ? "Good match. Consider adding the missing keywords for a stronger application."
                          : "Your resume needs some work. Review the suggestions below."}
                    </p>
                    {/* Download Actions */}
                    <div className="flex gap-2 pt-1">
                      <motion.button whileTap={{ scale: 0.97 }} onClick={() => handleDownload('pdf')} disabled={downloading !== null}
                        className="btn-primary text-sm py-2 px-4 flex-1">
                        {downloading === 'pdf' ? <Loader2 className="w-4 h-4 animate-spin" /> : <FileDown className="w-4 h-4" />}
                        {downloading === 'pdf' ? 'Generating...' : 'Download PDF'}
                      </motion.button>
                      <motion.button whileTap={{ scale: 0.97 }} onClick={() => handleDownload('docx')} disabled={downloading !== null}
                        className="btn-secondary text-sm py-2 px-4 flex-1">
                        {downloading === 'docx' ? <Loader2 className="w-4 h-4 animate-spin" /> : <FileDown className="w-4 h-4" />}
                        {downloading === 'docx' ? 'Generating...' : 'Download DOCX'}
                      </motion.button>
                    </div>
                  </div>
                </div>

                {/* Keywords */}
                <div className="card space-y-4">
                  <div>
                    <div className="flex items-center gap-2 mb-2">
                      <CheckCircle2 className="w-4 h-4 text-secondary-600" />
                      <h4 className="section-title">Matched Keywords</h4>
                      <span className="text-xs text-muted">({tailorResult.matchedKeywords.length})</span>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {tailorResult.matchedKeywords.length > 0
                        ? tailorResult.matchedKeywords.map(kw => <Chip key={kw} label={kw} variant="matched" />)
                        : <p className="text-xs text-muted">None found in current resume.</p>}
                    </div>
                  </div>

                  <div className="h-px bg-border" />

                  <div>
                    <div className="flex items-center gap-2 mb-2">
                      <XCircle className="w-4 h-4 text-accent-500" />
                      <h4 className="section-title">Missing Keywords</h4>
                      <span className="text-xs text-muted">({tailorResult.missingKeywords.length})</span>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {tailorResult.missingKeywords.length > 0
                        ? tailorResult.missingKeywords.map(kw => <Chip key={kw} label={kw} variant="missing" />)
                        : <p className="text-xs text-secondary-700">All important keywords are in your resume.</p>}
                    </div>
                  </div>
                </div>

                {/* Suggestions */}
                {tailorResult.suggestions.length > 0 && (
                  <div className="card">
                    <div className="flex items-center gap-2 mb-3">
                      <Lightbulb className="w-4 h-4 text-primary-500" />
                      <h4 className="section-title">Improvement Suggestions</h4>
                    </div>
                    <div className="space-y-2">
                      {tailorResult.suggestions.map((sug, i) => <SuggestionCard key={i} text={sug} index={i} />)}
                    </div>
                  </div>
                )}

                {/* Changes made */}
                {tailorResult.changes.length > 0 && (
                  <div className="card">
                    <h4 className="section-title mb-3">Changes Made by AI</h4>
                    <ul className="space-y-1">
                      {tailorResult.changes.map((change, i) => (
                        <li key={i} className="text-xs text-body flex gap-2">
                          <span className="text-secondary-500 shrink-0">•</span> {change}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </motion.div>
  );
}
