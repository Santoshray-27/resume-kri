import { useState } from 'react';
import { motion, AnimatePresence, type Variants } from 'framer-motion';
import {
  Sparkles,
  Target,
  FileSearch,
  Download,
  Lightbulb
} from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { tailorResume, generatePdf, generateDocx, downloadBlob } from '../lib/api';
import { CircularProgress } from '../components/CircularProgress';
import { Chip, SuggestionCard, Skeleton, Button } from '../components/UI';
import { StatusBanner } from '../components/Feedback';
import ResumePreview from '../components/ResumePreview';
import ScoreComparison from '../components/ScoreComparison';

const pageVariants: Variants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.5, ease: "easeOut" } },
};

type LoadState = 'idle' | 'loading' | 'done' | 'error';

export default function Tailor() {
  const { resume, jobDescription, targetRole, tailorResult, setJobDescription, setTargetRole, setTailorResult, addToHistory } = useAppStore();
  const [loadState, setLoadState] = useState<LoadState>(tailorResult ? 'done' : 'idle');
  const [errorMsg, setErrorMsg] = useState('');
  const [downloading, setDownloading] = useState<'pdf' | 'docx' | null>(null);
  const [viewMode, setViewMode] = useState<'analysis' | 'preview' | 'scoring'>('analysis');

  const canTailor = jobDescription.trim().length >= 50;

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
      const msg = err instanceof Error ? err.message : 'Failed to connect to the AI engine.';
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
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="p-8 max-w-[1400px] mx-auto">
      {/* Header Area */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-12">
        <div className="space-y-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-primary/10 text-primary text-[10px] font-black uppercase tracking-widest border border-primary/10">
            <Sparkles className="w-3 h-3" /> AI Engine v2.0
          </div>
          <h2 className="text-4xl font-black tracking-tight text-heading">Tailor Resume</h2>
          <p className="text-muted-foreground text-sm max-w-xl font-medium">
            Optimize your resume for specific job descriptions using our neural AI tailoring engine.
          </p>
        </div>

        {/* Multi-step indicator */}
        <div className="flex items-center gap-3">
          {[1, 2, 3].map((step) => (
            <div key={step} className="flex items-center gap-3">
              <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold transition-all duration-300 ${
                (step === 1 && loadState === 'idle') || (step === 2 && loadState === 'loading') || (step === 3 && loadState === 'done')
                  ? 'bg-primary text-white shadow-lg shadow-primary/20 scale-110'
                  : 'bg-muted text-muted-foreground'
              }`}>
                {step}
              </div>
              {step < 3 && <div className="w-8 h-0.5 bg-muted rounded-full" />}
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-[1fr_450px] gap-12">
        {/* LEFT - Input Section */}
        <div className="space-y-8">
          <div className="grid grid-cols-1 gap-6">
            <div className="bg-card rounded-2xl border p-8 shadow-modern space-y-6">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-lg bg-secondary/10 text-secondary">
                  <Target className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-bold text-heading">Target Position</h3>
              </div>
              <input
                className="input-modern"
                placeholder="e.g. Senior Product Designer"
                value={targetRole}
                onChange={e => setTargetRole(e.target.value)}
              />

              <div className="flex items-center justify-between pt-2">
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-primary/10 text-primary">
                    <FileSearch className="w-5 h-5" />
                  </div>
                  <h3 className="text-lg font-bold text-heading">Job Description</h3>
                </div>
                <span className={`text-[10px] font-black uppercase tracking-widest ${jobDescription.length >= 50 ? 'text-secondary' : 'text-muted-foreground'}`}>
                  {jobDescription.length} Characters
                </span>
              </div>
              <textarea
                className="input-modern min-h-[350px] py-4 resize-none font-medium leading-relaxed"
                placeholder="Paste the full job description here..."
                value={jobDescription}
                onChange={e => setJobDescription(e.target.value)}
              />
            </div>
          </div>

          <AnimatePresence>
            {loadState === 'error' && (
              <StatusBanner type="error" message={errorMsg} />
            )}
            {!canTailor && jobDescription.length > 0 && jobDescription.length < 50 && (
              <StatusBanner type="loading" message="Job description is too short (min 50 chars)." />
            )}
          </AnimatePresence>

          <Button
            onClick={handleTailor}
            disabled={!canTailor || loadState === 'loading'}
            isLoading={loadState === 'loading'}
            className="w-full h-16 text-lg shadow-2xl shadow-primary/20"
          >
            {loadState === 'loading' ? 'Engineering Your Success...' : 'Tailor Resume with AI'}
          </Button>
        </div>

        {/* RIGHT - Results Section */}
        <div className="relative">
          <AnimatePresence mode="wait">
            {loadState === 'idle' && !tailorResult && (
              <motion.div
                key="idle"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                className="h-full min-h-[600px] rounded-3xl border-2 border-dashed border-muted flex flex-col items-center justify-center p-12 text-center bg-muted/10"
              >
                <div className="w-20 h-20 rounded-3xl bg-white shadow-xl flex items-center justify-center mb-6">
                  <Sparkles className="w-10 h-10 text-primary animate-pulse" />
                </div>
                <h4 className="text-xl font-bold text-heading mb-2">Ready to Optimize</h4>
                <p className="text-sm text-muted-foreground font-medium max-w-[280px]">
                  Your ATS analysis and tailored resume suggestions will appear here.
                </p>
              </motion.div>
            )}

            {loadState === 'loading' && (
              <motion.div
                key="loading"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="space-y-6"
              >
                <div className="bg-card rounded-3xl border p-10 flex flex-col items-center gap-6 shadow-modern">
                  <Skeleton className="w-32 h-32 rounded-full" />
                  <div className="space-y-3 w-full">
                    <Skeleton className="h-6 w-3/4 mx-auto" />
                    <Skeleton className="h-4 w-1/2 mx-auto opacity-50" />
                  </div>
                </div>
                <div className="bg-card rounded-3xl border p-8 space-y-4 shadow-modern">
                  <Skeleton className="h-5 w-32" />
                  <div className="flex flex-wrap gap-2">
                    {Array(8).fill(0).map((_, i) => <Skeleton key={i} className="h-8 w-24 rounded-lg" />)}
                  </div>
                </div>
              </motion.div>
            )}

            {(loadState === 'done' || tailorResult) && tailorResult && (
              <motion.div
                key="done"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                className="space-y-6"
              >
                {/* Score & Actions */}
                <div className="bg-card rounded-3xl border p-10 shadow-modern flex flex-col items-center text-center">
                  <CircularProgress value={tailorResult.atsScore} size={160} strokeWidth={12} />

                  <div className="mt-8 space-y-2">
                    <h4 className="text-xl font-extrabold text-heading">
                      {tailorResult.atsScore >= 80 ? 'Excellent Match!' : 'Potential Match'}
                    </h4>
                    <p className="text-sm text-muted-foreground font-medium px-4">
                      {tailorResult.atsScore >= 80
                        ? 'Your profile is highly competitive for this role.'
                        : 'A few optimizations could significantly boost your score.'}
                    </p>
                  </div>

                  <div className="grid grid-cols-2 gap-4 w-full mt-10">
                    <Button
                      onClick={() => handleDownload('pdf')}
                      variant="outline"
                      isLoading={downloading === 'pdf'}
                      className="h-12 text-xs font-black uppercase tracking-widest"
                    >
                      {downloading !== 'pdf' && <Download className="w-4 h-4 mr-2" />} PDF
                    </Button>
                    <Button
                      onClick={() => handleDownload('docx')}
                      variant="outline"
                      isLoading={downloading === 'docx'}
                      className="h-12 text-xs font-black uppercase tracking-widest"
                    >
                      {downloading !== 'docx' && <Download className="w-4 h-4 mr-2" />} DOCX
                    </Button>
                  </div>

                  <div className="flex bg-muted/30 p-1 rounded-xl w-full mt-6">
                    <button
                      onClick={() => setViewMode('analysis')}
                      className={`flex-1 py-2 text-[10px] font-bold uppercase tracking-wider rounded-lg transition-all ${
                        viewMode === 'analysis' ? 'bg-white shadow-sm text-primary' : 'text-muted-foreground'
                      }`}
                    >
                      Analysis
                    </button>
                    <button
                      onClick={() => setViewMode('preview')}
                      className={`flex-1 py-2 text-[10px] font-bold uppercase tracking-wider rounded-lg transition-all ${
                        viewMode === 'preview' ? 'bg-white shadow-sm text-primary' : 'text-muted-foreground'
                      }`}
                    >
                      Preview
                    </button>
                    <button
                      onClick={() => setViewMode('scoring')}
                      className={`flex-1 py-2 text-[10px] font-bold uppercase tracking-wider rounded-lg transition-all ${
                        viewMode === 'scoring' ? 'bg-white shadow-sm text-primary' : 'text-muted-foreground'
                      }`}
                    >
                      Scoring
                    </button>
                  </div>
                </div>

                <AnimatePresence mode="wait">
                  {viewMode === 'analysis' ? (
                    <motion.div
                      key="analysis"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -10 }}
                      className="space-y-6"
                    >
                      {/* Keywords Analysis */}
                      <div className="bg-card rounded-3xl border p-8 shadow-modern space-y-8">
                        <div className="space-y-4">
                          <div className="flex items-center justify-between">
                            <h4 className="text-xs font-black uppercase tracking-[0.2em] text-secondary">Found Keywords</h4>
                            <span className="text-xs font-bold text-muted-foreground bg-muted px-2 py-0.5 rounded-md">
                              {tailorResult.matchedKeywords.length}
                            </span>
                          </div>
                          <div className="flex flex-wrap gap-2">
                            {tailorResult.matchedKeywords.map(kw => <Chip key={kw} label={kw} variant="matched" />)}
                          </div>
                        </div>

                        <div className="h-px bg-border/50" />

                        <div className="space-y-4">
                          <div className="flex items-center justify-between">
                            <h4 className="text-xs font-black uppercase tracking-[0.2em] text-primary">Missing Impact</h4>
                            <span className="text-xs font-bold text-muted-foreground bg-muted px-2 py-0.5 rounded-md">
                              {tailorResult.missingKeywords.length}
                            </span>
                          </div>
                          <div className="flex flex-wrap gap-2">
                            {tailorResult.missingKeywords.map(kw => <Chip key={kw} label={kw} variant="missing" />)}
                          </div>
                        </div>
                      </div>

                      {/* AI Suggestions */}
                      <div className="bg-card rounded-3xl border p-8 shadow-modern space-y-6">
                        <div className="flex items-center gap-3">
                          <Lightbulb className="w-5 h-5 text-amber-500" />
                          <h4 className="text-lg font-bold text-heading">Strategic Insights</h4>
                        </div>
                        <div className="space-y-3">
                          {tailorResult.suggestions.map((sug, i) => (
                            <SuggestionCard key={i} text={sug} index={i} />
                          ))}
                        </div>
                      </div>
                    </motion.div>
                  ) : viewMode === 'preview' ? (
                    <motion.div
                      key="preview"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -10 }}
                      className="rounded-3xl border shadow-2xl bg-white overflow-hidden theme-light"
                    >
                      <ResumePreview
                        resume={tailorResult.tailoredResume}
                        hallucinationReport={tailorResult.hallucinationReport}
                      />
                    </motion.div>
                  ) : (
                    <motion.div
                      key="scoring"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -10 }}
                    >
                      {tailorResult.comparisonReport ? (
                        <ScoreComparison report={tailorResult.comparisonReport} />
                      ) : (
                        <div className="p-12 text-center bg-muted/20 rounded-3xl border border-dashed">
                          <p className="text-muted-foreground">Scoring report not available for this session.</p>
                        </div>
                      )}
                    </motion.div>
                  )}
                </AnimatePresence>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </motion.div>
  );
}
