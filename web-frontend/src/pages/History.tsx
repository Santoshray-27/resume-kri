// History Page
import { motion } from 'framer-motion';
import { History as HistoryIcon, Download, FileText, CalendarDays } from 'lucide-react';
import { useAppStore } from '../store/appStore';
import ATSScore from '../components/ATSScore';
import { generatePdf } from '../lib/api';
import { useState } from 'react';

const pageVariants = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.35 } },
};

export default function History() {
  const { history, tailorResult } = useAppStore();
  const [downloading, setDownloading] = useState<string | null>(null);

  const handleDownload = async (entryId: string, result: typeof tailorResult) => {
    if (!result) return;
    setDownloading(entryId);
    try {
      const blob = await generatePdf(result.tailoredResume);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `Resume_${entryId}.pdf`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch { /* empty */ } finally { setDownloading(null); }
  };

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="p-4 md:p-6 xl:p-8">
      <div className="mb-7">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-secondary-100 text-secondary-800 text-xs font-semibold border border-secondary-300 mb-3">
          <HistoryIcon className="w-3 h-3" /> Saved Runs
        </div>
        <h2 className="text-heading text-2xl font-black tracking-tight">Tailor History</h2>
        <p className="text-body text-sm mt-1">Review and download your previous resume tailoring sessions.</p>
      </div>

      {history.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 gap-4 text-center">
          <div className="w-20 h-20 rounded-2xl bg-primary-50 flex items-center justify-center">
            <FileText className="w-9 h-9 text-primary-300" />
          </div>
          <div>
            <p className="font-semibold text-heading">No history yet</p>
            <p className="text-sm text-muted mt-1">Your tailoring runs will appear here after you tailor your first resume.</p>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {history.map((entry, i) => (
            <motion.div
              key={entry.id}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.06 }}
              whileHover={{ y: -3, boxShadow: '0 8px 30px rgba(44,104,123,0.12)' }}
              className="card flex flex-col gap-4 cursor-default"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex-1 min-w-0">
                  <h3 className="font-bold text-heading truncate text-sm">{entry.title || 'Tailor Run'}</h3>
                  <div className="flex items-center gap-1 text-muted text-[11px] mt-0.5">
                    <CalendarDays className="w-3 h-3" />
                    {new Date(entry.createdAt).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' })}
                  </div>
                </div>
                {/* Score badge */}
                <span className={`px-2.5 py-1 rounded-full text-xs font-bold ${entry.atsScore >= 75 ? 'bg-secondary-100 text-secondary-800' : entry.atsScore >= 50 ? 'bg-primary-50 text-primary-700' : 'bg-accent-50 text-accent-700'}`}>
                  {entry.atsScore} ATS
                </span>
              </div>

              <div className="flex justify-center">
                <ATSScore score={entry.atsScore} />
              </div>

              {/* Keyword counts */}
              <div className="flex gap-2">
                <div className="flex-1 rounded-xl bg-secondary-50 border border-secondary-200 px-3 py-2 text-center">
                  <p className="text-lg font-black text-secondary-700">{entry.result.matchedKeywords.length}</p>
                  <p className="text-[10px] text-secondary-600 font-medium">Matched</p>
                </div>
                <div className="flex-1 rounded-xl bg-accent-50 border border-accent-200 px-3 py-2 text-center">
                  <p className="text-lg font-black text-accent-600">{entry.result.missingKeywords.length}</p>
                  <p className="text-[10px] text-accent-600 font-medium">Missing</p>
                </div>
              </div>

              {/* Actions */}
              <motion.button
                whileTap={{ scale: 0.97 }}
                onClick={() => handleDownload(entry.id, entry.result)}
                disabled={downloading === entry.id}
                className="btn-primary w-full text-sm py-2.5"
              >
                {downloading === entry.id ? (
                  <>Generating PDF...</>
                ) : (
                  <><Download className="w-4 h-4" /> Download PDF</>
                )}
              </motion.button>
            </motion.div>
          ))}
        </div>
      )}
    </motion.div>
  );
}
