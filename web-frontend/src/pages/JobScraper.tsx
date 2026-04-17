import { useState, useEffect } from 'react';
import { motion, AnimatePresence, type Variants } from 'framer-motion';
import { Globe, Search, ExternalLink, Copy, Sparkles, Zap, History } from 'lucide-react';
import { SectionCard, FormField, Button, Chip } from '../components/UI';
import { StatusBanner } from '../components/Feedback';
import { useAppStore } from '../store/appStore';

const pageVariants: Variants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.5, ease: "easeOut" } },
};

interface ScrapedJob {
  url: string;
  title?: string;
  company?: string;
  description: string;
  source: string;
  scrapedAt: string;
}

export default function JobScraper() {
  const { setJobDescription, setTargetRole, settings } = useAppStore();
  const [url, setUrl] = useState('');
  const [isScraping, setIsScraping] = useState(false);
  const [scrapedJob, setScrapedJob] = useState<ScrapedJob | null>(null);
  const [error, setError] = useState('');
  const [scrapeHistory, setScrapeHistory] = useState<ScrapedJob[]>([]);

  useEffect(() => {
    const saved = localStorage.getItem('resumeforge-scraped-jobs');
    if (saved) {
      try {
        setScrapeHistory(JSON.parse(saved));
      } catch (e) {
        console.error('Failed to load scraped jobs history:', e);
      }
    }
  }, []);

  const scrapeJobDescription = async () => {
    if (!url.trim()) return;

    setIsScraping(true);
    setError('');
    setScrapedJob(null);

    try {
      const response = await fetch(`${settings.apiUrl}/api/scrape-job`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: url.trim() }),
      });

      if (!response.ok) throw new Error('Neural extraction failed. Gateway timeout or invalid URL.');

      const data = await response.json();
      const jobData: ScrapedJob = {
        url: url.trim(),
        title: data.title,
        company: data.company,
        description: data.description,
        source: data.source || 'web',
        scrapedAt: new Date().toISOString(),
      };

      setScrapedJob(jobData);
      const updatedHistory = [jobData, ...scrapeHistory.slice(0, 9)];
      setScrapeHistory(updatedHistory);
      localStorage.setItem('resumeforge-scraped-jobs', JSON.stringify(updatedHistory));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Deep link analysis failed.');
    } finally {
      setIsScraping(false);
    }
  };

  const useScrapedJob = () => {
    if (!scrapedJob) return;
    setJobDescription(scrapedJob.description);
    if (scrapedJob.title) setTargetRole(scrapedJob.title);
    alert('Extracted data synced with Neural Engine.');
  };

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="p-8 max-w-[1200px] mx-auto space-y-12">
      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-primary/10 text-primary text-[10px] font-black uppercase tracking-widest border border-primary/10">
          <Globe className="w-3 h-3" /> External Data Sync
        </div>
        <h2 className="text-4xl font-black tracking-tight text-heading">Job Scraper</h2>
        <p className="text-muted-foreground text-sm max-w-xl font-medium">
          Extract detailed job requirements and metadata from any professional job board instantly.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-[1fr_350px] gap-12 items-start">
        <div className="space-y-8">
          <SectionCard title="Target Analysis" icon={<Search className="w-5 h-5" />}>
            <div className="space-y-6 pt-2">
              <FormField label="Job Portal URL" description="Supported: LinkedIn, Indeed, Glassdoor, Greenhouse, etc.">
                <div className="flex gap-3">
                  <input
                    type="url"
                    value={url}
                    onChange={(e) => setUrl(e.target.value)}
                    placeholder="https://www.linkedin.com/jobs/view/..."
                    className="input-modern font-mono text-xs"
                    onKeyPress={(e) => e.key === 'Enter' && scrapeJobDescription()}
                  />
                  <Button
                    onClick={scrapeJobDescription}
                    isLoading={isScraping}
                    className="px-8 shadow-xl shadow-primary/20"
                  >
                    Sync
                  </Button>
                </div>
              </FormField>

              <AnimatePresence>
                {error && <StatusBanner type="error" message={error} />}
              </AnimatePresence>
            </div>
          </SectionCard>

          <AnimatePresence>
            {scrapedJob && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.95 }}
                className="bg-card rounded-3xl border shadow-modern overflow-hidden"
              >
                <div className="p-8 space-y-6">
                  <div className="flex items-start justify-between">
                    <div className="space-y-1">
                      <h3 className="text-2xl font-black text-heading leading-tight">{scrapedJob.title || 'Extracted Role'}</h3>
                      <div className="flex items-center gap-3">
                        <span className="text-sm font-bold text-primary">{scrapedJob.company || 'Private Entity'}</span>
                        <div className="w-1 h-1 rounded-full bg-muted-foreground" />
                        <Chip label={scrapedJob.source} variant="matched" />
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <Button variant="outline" className="p-3 rounded-xl" onClick={() => window.open(scrapedJob.url, '_blank')}>
                        <ExternalLink className="w-4 h-4" />
                      </Button>
                      <Button variant="outline" className="p-3 rounded-xl" onClick={() => {
                        navigator.clipboard.writeText(scrapedJob.description);
                        alert('Requirements copied to clipboard.');
                      }}>
                        <Copy className="w-4 h-4" />
                      </Button>
                    </div>
                  </div>

                  <div className="p-6 bg-muted/30 rounded-2xl border border-muted/50 max-h-[400px] overflow-y-auto">
                    <p className="text-body text-[13px] leading-relaxed font-medium whitespace-pre-wrap">
                      {scrapedJob.description}
                    </p>
                  </div>

                  <Button onClick={useScrapedJob} variant="secondary" className="w-full h-14 text-sm font-black uppercase tracking-[0.2em]">
                    <Sparkles className="w-4 h-4 mr-3" /> Load into Neural Engine
                  </Button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        <aside className="space-y-8">
          <div className="bg-primary p-6 rounded-3xl shadow-xl shadow-primary/20 relative overflow-hidden group">
            <Zap className="absolute -right-4 -bottom-4 w-32 h-32 text-white/10 -rotate-12 group-hover:scale-110 transition-transform duration-500" />
            <h4 className="text-xs font-black uppercase tracking-[0.2em] text-white/70 mb-4 relative z-10">Neural Extract</h4>
            <p className="text-sm text-white font-bold leading-relaxed relative z-10">
              Our AI automatically bypasses common scrapers to get clean, structured data.
            </p>
          </div>

          {scrapeHistory.length > 0 && (
            <div className="space-y-4">
              <div className="flex items-center gap-2 px-2">
                <History className="w-4 h-4 text-muted-foreground" />
                <h4 className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Recent Syncs</h4>
              </div>
              <div className="space-y-3">
                {scrapeHistory.map((job, idx) => (
                  <button
                    key={idx}
                    onClick={() => setScrapedJob(job)}
                    className="w-full text-left p-4 rounded-2xl border bg-card hover:border-primary/30 transition-all group"
                  >
                    <p className="text-xs font-bold text-heading truncate group-hover:text-primary transition-colors">{job.title || 'Untitled'}</p>
                    <p className="text-[10px] text-muted-foreground font-medium mt-1">{new Date(job.scrapedAt).toLocaleDateString()}</p>
                  </button>
                ))}
              </div>
            </div>
          )}
        </aside>
      </div>
    </motion.div>
  );
}
