import { motion, type Variants } from 'framer-motion';
import { History as HistoryIcon, FileText, CalendarDays, Trash2 } from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { CircularProgress } from '../components/CircularProgress';
import { generatePdf, downloadBlob } from '../lib/api';
import { useState } from 'react';
import { Button } from '../components/UI';

const pageVariants: Variants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.5 } },
};

export default function History() {
  const { history, removeFromHistory } = useAppStore();
  const [downloading, setDownloading] = useState<string | null>(null);

  const handleDownload = async (entry: typeof history[0]) => {
    if (!entry.result) return;
    setDownloading(entry.id);
    try {
      const candidateName = (entry.result.tailoredResume.personalInfo.name || 'Resume').replace(/\s+/g, '_');
      const filename = `${candidateName}_Tailored_${entry.role ? entry.role.replace(/\s+/g, '_') + '_' : ''}History.pdf`;
      const blob = await generatePdf(entry.result.tailoredResume);
      downloadBlob(blob, filename);
    } catch { /* empty */ } finally { setDownloading(null); }
  };

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="p-8 max-w-[1400px] mx-auto">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-12">
        <div className="space-y-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-primary/10 text-primary text-[10px] font-black uppercase tracking-widest border border-primary/10">
            <HistoryIcon className="w-3 h-3" /> Storage Archive
          </div>
          <h2 className="text-4xl font-black tracking-tight text-heading">History</h2>
          <p className="text-muted-foreground text-sm max-w-xl font-medium">
            Access and manage all your previous resume tailoring results and ATS analysis.
          </p>
        </div>
      </div>

      {history.length === 0 ? (
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="flex flex-col items-center justify-center py-32 rounded-3xl border-2 border-dashed border-muted bg-muted/5 text-center"
        >
          <div className="w-24 h-24 rounded-3xl bg-white shadow-xl flex items-center justify-center mb-8">
            <FileText className="w-10 h-10 text-muted-foreground opacity-40" />
          </div>
          <h4 className="text-xl font-bold text-heading mb-2">No history recorded</h4>
          <p className="text-sm text-muted-foreground font-medium max-w-[320px]">
            Your tailored resumes will automatically appear here once you start using the engine.
          </p>
        </motion.div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-8">
          {history.map((entry, i) => (
            <motion.div
              key={entry.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              whileHover={{ y: -5 }}
              className="bg-card rounded-3xl border shadow-modern p-6 flex flex-col gap-6 group hover:shadow-modern-hover transition-all duration-300"
            >
              <div className="flex items-start justify-between">
                <div className="space-y-1 min-w-0">
                  <h3 className="font-bold text-heading truncate text-base pr-4">
                    {entry.role || entry.title || 'Product Design Role'}
                  </h3>
                  <div className="flex items-center gap-1.5 text-muted-foreground text-[10px] font-bold uppercase tracking-widest">
                    <CalendarDays className="w-3 h-3" />
                    {new Date(entry.createdAt).toLocaleDateString('en-US', {
                      month: 'short',
                      day: 'numeric',
                      year: 'numeric'
                    })}
                  </div>
                </div>
                <button
                  onClick={() => removeFromHistory(entry.id)}
                  className="p-2 rounded-xl text-muted-foreground hover:text-destructive hover:bg-destructive/5 transition-all opacity-0 group-hover:opacity-100"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>

              <div className="flex justify-center py-4 bg-muted/10 rounded-2xl border border-muted/20">
                <CircularProgress value={entry.atsScore} size={110} strokeWidth={8} />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="rounded-2xl bg-secondary/5 border border-secondary/10 p-3 text-center">
                  <p className="text-xl font-black text-secondary">{entry.result.matchedKeywords.length}</p>
                  <p className="text-[9px] text-muted-foreground font-black uppercase tracking-widest">Matched</p>
                </div>
                <div className="rounded-2xl bg-primary/5 border border-primary/10 p-3 text-center">
                  <p className="text-xl font-black text-primary">{entry.result.missingKeywords.length}</p>
                  <p className="text-[9px] text-muted-foreground font-black uppercase tracking-widest">Missing</p>
                </div>
              </div>

              <Button
                onClick={() => handleDownload(entry)}
                variant="outline"
                isLoading={downloading === entry.id}
                className="w-full h-12 text-[10px] font-black uppercase tracking-[0.2em]"
              >
                {downloading === entry.id ? 'Processing...' : 'Download PDF Archive'}
              </Button>
            </motion.div>
          ))}
        </div>
      )}
    </motion.div>
  );
}
