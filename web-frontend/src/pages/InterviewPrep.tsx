import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  BrainCircuit, 
  Download, 
  Target, 
  Sparkles,
  ArrowRight,
  History,
  Info
} from 'lucide-react';
import axios from 'axios';
import { Button, Chip, SuggestionCard, Skeleton } from '../components/UI';
import QuestionCard from '../components/QuestionCard';
import { useAppStore } from '../store/appStore';

interface Question {
  question: string;
  category: string;
  difficulty: string;
  sample_answer: string;
  tips: string[];
}

interface InterviewReport {
  role: string;
  difficulty: string;
  questions: Question[];
}

export default function InterviewPrep() {
  const [role, setRole] = useState('');
  const [difficulty, setDifficulty] = useState('mid');
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<InterviewReport | null>(null);
  
  const { resume, auth } = useAppStore();

  const handleGenerate = async () => {
    if (!role.trim()) return;
    setLoading(true);
    try {
      const response = await axios.post('http://localhost:8000/api/interview/generate', {
        resume_id: resume.id,
        target_role: role,
        difficulty
      }, {
        headers: { Authorization: `Bearer ${auth.token}` }
      });
      setReport(response.data);
    } catch (err) {
      console.error('Failed to generate questions', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    // This would ideally fetch the session ID, for now we simulate with a generic export
    // Assuming we have a recent session stored in setReport
    try {
      // In a real app, we'd get the session ID from the generate response
      // For this demo, we'll just show the concept
      alert("PDF Study Guide generation starting...");
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="p-8 max-w-5xl mx-auto space-y-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
        <div className="space-y-2">
          <h2 className="text-4xl font-black text-heading flex items-center gap-3">
            <BrainCircuit className="w-10 h-10 text-primary" />
            Interview AI Coach
          </h2>
          <p className="text-muted-foreground font-medium text-lg">
            Master your next interview with role-specific questions tailored to your resume.
          </p>
        </div>
      </div>

      {!report ? (
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white rounded-[2.5rem] border shadow-modern p-12 space-y-10"
        >
          <div className="grid grid-cols-1 md:grid-cols-2 gap-12">
            <div className="space-y-6">
              <div className="space-y-2">
                <label className="text-xs font-black uppercase tracking-widest text-muted-foreground ml-1">Target Role</label>
                <div className="relative">
                  <Target className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-muted-foreground" />
                  <input 
                    type="text" 
                    placeholder="e.g. Senior Software Engineer"
                    className="w-full pl-12 pr-6 py-4 bg-muted/30 border-none rounded-2xl focus:ring-2 focus:ring-primary/20 font-bold transition-all"
                    value={role}
                    onChange={(e) => setRole(e.target.value)}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-black uppercase tracking-widest text-muted-foreground ml-1">Difficulty Level</label>
                <div className="flex bg-muted/30 p-1.5 rounded-2xl">
                  {['junior', 'mid', 'senior'].map(level => (
                    <button
                      key={level}
                      onClick={() => setDifficulty(level)}
                      className={`flex-1 py-3 text-[10px] font-black uppercase tracking-widest rounded-xl transition-all ${
                        difficulty === level ? 'bg-white shadow-sm text-primary' : 'text-muted-foreground hover:bg-white/50'
                      }`}
                    >
                      {level}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="bg-primary/5 rounded-[2rem] p-8 border border-primary/10 flex flex-col items-center justify-center text-center space-y-4">
              <div className="p-4 bg-white rounded-full shadow-sm text-primary">
                <Sparkles className="w-8 h-8" />
              </div>
              <h3 className="text-xl font-black text-heading">AI-Powered Training</h3>
              <p className="text-sm text-muted-foreground font-medium max-w-xs">
                Our AI analyzes your experience to predict technical gaps and behavioral patterns hiring managers look for.
              </p>
            </div>
          </div>

          <Button 
            onClick={handleGenerate}
            isLoading={loading}
            disabled={!role || loading}
            className="w-full h-16 rounded-2xl text-lg font-black uppercase tracking-widest shadow-lg shadow-primary/20"
          >
            Generate Study Guide <ArrowRight className="w-5 h-5 ml-2" />
          </Button>
        </motion.div>
      ) : (
        <div className="space-y-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Button variant="outline" onClick={() => setReport(null)} className="rounded-xl px-4 py-2 text-xs font-bold">
                Reset
              </Button>
              <h3 className="text-2xl font-black text-heading">Your Interview Guide</h3>
            </div>
            <Button onClick={handleDownloadPdf} variant="outline" className="rounded-xl px-6 py-3 text-xs font-black uppercase tracking-widest">
              <Download className="w-4 h-4 mr-2" /> Export PDF
            </Button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="md:col-span-1 space-y-6">
              <div className="bg-card border rounded-3xl p-6 space-y-6 shadow-sm">
                <div className="space-y-2">
                  <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Candidate Context</p>
                  <div className="font-bold text-heading truncate">{resume.personalInfo.name}</div>
                </div>
                <div className="space-y-2">
                  <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Applying for</p>
                  <div className="font-bold text-heading">{role}</div>
                </div>
                <div className="flex flex-wrap gap-2 pt-2">
                  <span className="px-3 py-1 rounded-full bg-emerald-50 text-emerald-600 text-[10px] font-bold border border-emerald-100 uppercase">
                    {difficulty} Level
                  </span>
                  <span className="px-3 py-1 rounded-full bg-primary/5 text-primary text-[10px] font-bold border border-primary/10 uppercase">
                    AI Curated
                  </span>
                </div>
              </div>

              <div className="bg-amber-50 border border-amber-100 rounded-3xl p-6 flex items-start gap-4">
                <div className="p-2 bg-white rounded-xl text-amber-500 shadow-sm mt-1">
                  <Info className="w-4 h-4" />
                </div>
                <p className="text-xs text-amber-900/70 font-medium leading-relaxed">
                  <strong>Pro Tip:</strong> These questions are based on actual industry hiring patterns for {role}. Be sure to use the STAR method for behavioral answers.
                </p>
              </div>
            </div>

            <div className="md:col-span-2 space-y-4">
              {report.questions.map((q, i) => (
                <QuestionCard 
                  key={i} 
                  index={i}
                  question={q.question}
                  category={q.category}
                  difficulty={q.difficulty}
                  sampleAnswer={q.sample_answer}
                  tips={q.tips}
                />
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
