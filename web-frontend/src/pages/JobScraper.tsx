import { useState } from 'react';
import { motion } from 'framer-motion';
import { Globe, Search, Loader2, AlertCircle, CheckCircle, ExternalLink, Copy, FileText } from 'lucide-react';
import { SectionCard, FormField } from '../components/UI';
import { useAppStore } from '../store/appStore';

const pageVariants = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.35 } },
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
  const [history, setHistory] = useState<ScrapedJob[]>([]);

  // Load history from localStorage
  useState(() => {
    const saved = localStorage.getItem('resumeforge-scraped-jobs');
    if (saved) {
      try {
        setHistory(JSON.parse(saved));
      } catch (e) {
        console.error('Failed to load scraped jobs history:', e);
      }
    }
  });

  const scrapeJobDescription = async () => {
    if (!url.trim()) return;

    setIsScraping(true);
    setError('');
    setScrapedJob(null);

    try {
      // Use the backend scraping endpoint
      const response = await fetch(`${settings.apiUrl}/api/scrape-job`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ url: url.trim() }),
      });

      if (!response.ok) {
        throw new Error('Failed to scrape job description');
      }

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

      // Add to history
      const updatedHistory = [jobData, ...history.slice(0, 9)]; // Keep last 10
      setHistory(updatedHistory);
      localStorage.setItem('resumeforge-scraped-jobs', JSON.stringify(updatedHistory));

    } catch (err) {
      console.error('Scraping error:', err);
      setError(err instanceof Error ? err.message : 'Failed to scrape job description');

      // Fallback: try to fetch the page content directly (limited by CORS)
      try {
        const response = await fetch(`https://api.allorigins.win/get?url=${encodeURIComponent(url.trim())}`);
        if (response.ok) {
          const data = await response.json();
          const parser = new DOMParser();
          const doc = parser.parseFromString(data.contents, 'text/html');

          // Extract job description using common selectors
          const selectors = [
            '[data-testid="job-description"]',
            '.job-description',
            '.jobsearch-JobMetadataHeader-item',
            '.description',
            '[class*="description"]',
            'article',
            'main'
          ];

          let description = '';
          for (const selector of selectors) {
            const element = doc.querySelector(selector);
            if (element && element.textContent && element.textContent.length > 100) {
              description = element.textContent.trim();
              break;
            }
          }

          if (description) {
            const jobData: ScrapedJob = {
              url: url.trim(),
              description: description.substring(0, 5000), // Limit length
              source: 'fallback-scraper',
              scrapedAt: new Date().toISOString(),
            };

            setScrapedJob(jobData);
            setError('');
            return;
          }
        }
      } catch (fallbackErr) {
        console.error('Fallback scraping failed:', fallbackErr);
      }
    } finally {
      setIsScraping(false);
    }
  };

  const useScrapedJob = () => {
    if (!scrapedJob) return;

    setJobDescription(scrapedJob.description);
    if (scrapedJob.title) {
      setTargetRole(scrapedJob.title);
    }

    alert('Job description has been loaded into the Tailor page!');
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    alert('Copied to clipboard!');
  };

  const loadFromHistory = (job: ScrapedJob) => {
    setScrapedJob(job);
    setUrl(job.url);
  };

  return (
    <motion.div
      variants={pageVariants}
      initial="initial"
      animate="animate"
      className="max-w-4xl mx-auto space-y-6"
    >
      {/* Header */}
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
          <Globe className="inline-block w-8 h-8 mr-3" />
          Job Scraper
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          Extract job descriptions from job posting URLs
        </p>
      </div>

      {/* URL Input */}
      <SectionCard title="Scrape Job Description" icon={<Search className="w-5 h-5" />}>
        <div className="space-y-4">
          <FormField label="Job Posting URL">
            <div className="flex space-x-3">
              <input
                type="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://www.linkedin.com/jobs/... or https://www.indeed.com/..."
                className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
                onKeyPress={(e) => e.key === 'Enter' && scrapeJobDescription()}
              />
              <button
                onClick={scrapeJobDescription}
                disabled={!url.trim() || isScraping}
                className="flex items-center space-x-2 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isScraping ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <Search className="w-4 h-4" />
                )}
                <span>{isScraping ? 'Scraping...' : 'Scrape'}</span>
              </button>
            </div>
          </FormField>

          {error && (
            <div className="flex items-center space-x-2 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
              <AlertCircle className="w-5 h-5 text-red-500" />
              <span className="text-red-700 dark:text-red-400">{error}</span>
            </div>
          )}
        </div>
      </SectionCard>

      {/* Scraped Result */}
      {scrapedJob && (
        <SectionCard title="Scraped Job Description" icon={<FileText className="w-5 h-5" />}>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-gray-900 dark:text-white">
                  {scrapedJob.title || 'Job Description'}
                </h3>
                {scrapedJob.company && (
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    {scrapedJob.company}
                  </p>
                )}
                <p className="text-xs text-gray-500 mt-1">
                  Scraped from {scrapedJob.source} • {new Date(scrapedJob.scrapedAt).toLocaleString()}
                </p>
              </div>

              <div className="flex space-x-2">
                <button
                  onClick={() => window.open(scrapedJob.url, '_blank')}
                  className="flex items-center space-x-1 px-3 py-1 text-blue-600 hover:text-blue-800 dark:text-blue-400 dark:hover:text-blue-300"
                >
                  <ExternalLink className="w-4 h-4" />
                  <span>View Original</span>
                </button>

                <button
                  onClick={() => copyToClipboard(scrapedJob.description)}
                  className="flex items-center space-x-1 px-3 py-1 text-gray-600 hover:text-gray-800 dark:text-gray-400 dark:hover:text-gray-300"
                >
                  <Copy className="w-4 h-4" />
                  <span>Copy</span>
                </button>
              </div>
            </div>

            <div className="bg-gray-50 dark:bg-gray-800 p-4 rounded-lg">
              <p className="text-gray-700 dark:text-gray-300 whitespace-pre-wrap text-sm leading-relaxed">
                {scrapedJob.description.length > 1000
                  ? `${scrapedJob.description.substring(0, 1000)}...`
                  : scrapedJob.description
                }
              </p>
              {scrapedJob.description.length > 1000 && (
                <p className="text-xs text-gray-500 mt-2">
                  Showing first 1000 characters. Full description available when loaded.
                </p>
              )}
            </div>

            <div className="flex justify-end">
              <button
                onClick={useScrapedJob}
                className="flex items-center space-x-2 px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
              >
                <CheckCircle className="w-4 h-4" />
                <span>Use This Job Description</span>
              </button>
            </div>
          </div>
        </SectionCard>
      )}

      {/* Scraping History */}
      {history.length > 0 && (
        <SectionCard title="Recent Scrapes" icon={<FileText className="w-5 h-5" />}>
          <div className="space-y-3">
            {history.map((job, index) => (
              <div
                key={index}
                className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800 rounded-lg cursor-pointer hover:bg-gray-100 dark:hover:bg-gray-700"
                onClick={() => loadFromHistory(job)}
              >
                <div className="flex-1">
                  <div className="flex items-center space-x-2">
                    <h4 className="font-medium text-gray-900 dark:text-white truncate">
                      {job.title || 'Job Description'}
                    </h4>
                    <span className="text-xs text-gray-500 bg-gray-200 dark:bg-gray-600 px-2 py-1 rounded">
                      {job.source}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400 truncate">
                    {job.url}
                  </p>
                  <p className="text-xs text-gray-500">
                    {new Date(job.scrapedAt).toLocaleDateString()}
                  </p>
                </div>

                <button
                  onClick={() => window.open(job.url, '_blank')}
                  className="p-2 text-gray-400 hover:text-blue-600"
                  title="Open original job posting"
                >
                  <ExternalLink className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </SectionCard>
      )}

      {/* Instructions */}
      <SectionCard title="How It Works" icon={<AlertCircle className="w-5 h-5" />}>
        <div className="space-y-3 text-sm text-gray-600 dark:text-gray-400">
          <p>
            <strong>Supported Sites:</strong> LinkedIn, Indeed, Greenhouse, Glassdoor, Ashby, and most other job sites.
          </p>
          <p>
            <strong>Limitations:</strong> Due to browser security restrictions, scraping may not work for all sites.
            For best results, consider using the browser extension version or a backend scraping service.
          </p>
          <p>
            <strong>Privacy:</strong> Job descriptions are stored locally in your browser and are not sent to external servers.
          </p>
        </div>
      </SectionCard>
    </motion.div>
  );
}