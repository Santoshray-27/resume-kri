import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  ChevronDown, 
  ChevronUp, 
  Lightbulb, 
  CheckCircle2, 
  AlertCircle,
  HelpCircle
} from 'lucide-react';

interface QuestionProps {
  question: string;
  category: string;
  difficulty: string;
  sampleAnswer: string;
  tips: string[];
  index: number;
}

export default function QuestionCard({ question, category, difficulty, sampleAnswer, tips, index }: QuestionProps) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      className="bg-white rounded-3xl border shadow-sm overflow-hidden hover:shadow-md transition-all"
    >
      <div 
        className="p-6 cursor-pointer flex items-start justify-between gap-4"
        onClick={() => setIsOpen(!isOpen)}
      >
        <div className="space-y-2">
          <div className="flex items-center gap-2">
            <span className={`px-2 py-0.5 rounded-lg text-[10px] font-black uppercase tracking-wider ${
              category === 'Technical' ? 'bg-blue-50 text-blue-600' :
              category === 'Behavioral' ? 'bg-purple-50 text-purple-600' :
              'bg-amber-50 text-amber-600'
            }`}>
              {category}
            </span>
            <span className="px-2 py-0.5 rounded-lg bg-muted text-[10px] font-bold text-muted-foreground uppercase">
              {difficulty}
            </span>
          </div>
          <h4 className="text-lg font-bold text-heading leading-tight">
            {question}
          </h4>
        </div>
        <div className="mt-1">
          {isOpen ? <ChevronUp className="w-5 h-5 text-muted-foreground" /> : <ChevronDown className="w-5 h-5 text-muted-foreground" />}
        </div>
      </div>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-t bg-muted/10 overflow-hidden"
          >
            <div className="p-6 space-y-6">
              {/* Sample Answer */}
              <div className="space-y-3">
                <div className="flex items-center gap-2 text-[10px] font-black uppercase tracking-[0.2em] text-primary">
                  <CheckCircle2 className="w-3 h-3" />
                  Sample Strategic Response
                </div>
                <div className="bg-white p-4 rounded-2xl border border-primary/10 shadow-sm text-sm text-heading leading-relaxed italic">
                  "{sampleAnswer}"
                </div>
              </div>

              {/* Tips */}
              <div className="space-y-3">
                <div className="flex items-center gap-2 text-[10px] font-black uppercase tracking-[0.2em] text-secondary">
                  <Lightbulb className="w-3 h-3" />
                  Expert Coaching Tips
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  {tips.map((tip, i) => (
                    <div key={i} className="flex items-start gap-2 text-[11px] font-medium text-muted-foreground">
                      <div className="w-1.5 h-1.5 rounded-full bg-secondary mt-1 flex-shrink-0" />
                      {tip}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
