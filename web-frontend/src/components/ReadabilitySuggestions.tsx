import { motion } from 'framer-motion';
import { Sparkles, ArrowRight } from 'lucide-react';

interface ReadabilitySuggestionsProps {
  suggestions: string[];
}

export default function ReadabilitySuggestions({ suggestions }: ReadabilitySuggestionsProps) {
  if (!suggestions || suggestions.length === 0) return null;

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2 px-1">
        <Sparkles className="w-4 h-4 text-primary" />
        <h5 className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Clarity Improvements</h5>
      </div>
      
      <div className="space-y-2">
        {suggestions.map((suggestion, idx) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: idx * 0.1 }}
            className="group flex items-start gap-3 p-3 bg-white border border-border/50 rounded-xl hover:border-primary/30 hover:shadow-sm transition-all cursor-default"
          >
            <div className="mt-1 w-1.5 h-1.5 rounded-full bg-primary/40 group-hover:bg-primary transition-colors flex-shrink-0" />
            <p className="text-xs font-semibold text-heading leading-relaxed">
              {suggestion}
            </p>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
