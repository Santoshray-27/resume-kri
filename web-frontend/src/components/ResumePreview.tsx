// Live Resume Preview Card
import { useState, useEffect } from 'react';
import type { Resume } from '../types/resume';
import { Mail, Phone, MapPin, Globe, GitBranch, Link2, AlertTriangle, ShieldCheck, Info, BookOpen, Sparkles } from 'lucide-react';
import type { HallucinationReport } from '../types/resume';
import axios from 'axios';
import { api } from '../lib/api';
import ReadabilityIndicator from './ReadabilityIndicator';
import ReadabilitySuggestions from './ReadabilitySuggestions';

interface ReadabilityReport {
  overall_score: number;
  complexity_level: string;
  suggestions: string[];
}

interface ResumePreviewProps {
  resume: Resume;
  hallucinationReport?: HallucinationReport;
}

export default function ResumePreview({ resume, hallucinationReport }: ResumePreviewProps) {
  const { personalInfo, experience, education, skills, projects } = resume;
  const [readability, setReadability] = useState<ReadabilityReport | null>(null);
  const [loadingReadability, setLoadingReadability] = useState(false);

  useEffect(() => {
    const fetchReadability = async () => {
      setLoadingReadability(true);
      try {
        const response = await api.post('/resume/readability', { resume });
        setReadability(response.data);
      } catch (error) {
        console.error('Failed to fetch readability:', error);
      } finally {
        setLoadingReadability(false);
      }
    };

    if (resume) {
      const timer = setTimeout(fetchReadability, 1000); // 1s Debounce
      return () => clearTimeout(timer);
    }
  }, [resume]);

  const flatSkills = Array.isArray(skills)
    ? skills
    : Object.values(skills as Record<string, string[]>).flat();

  const getSectionConfidence = (sectionName: string) => {
    return hallucinationReport?.section_scores.find(s => s.section.toLowerCase() === sectionName.toLowerCase());
  };

  const getSectionFlags = (sectionName: string) => {
    return hallucinationReport?.flags.filter(f => f.section.toLowerCase() === sectionName.toLowerCase()) || [];
  };

  return (
    <div className="bg-white shadow-card border border-border rounded-2xl overflow-hidden text-[11px] leading-relaxed font-[Inter] theme-light relative">
      {/* Hallucination Banner */}
      {hallucinationReport?.is_hallucinated && (
        <div className="bg-amber-50 border-b border-amber-200 px-4 py-2 flex items-center justify-between">
          <div className="flex items-center gap-2 text-amber-800 font-semibold">
            <AlertTriangle className="w-4 h-4" />
            <span>AI Authenticity Warning: Potential fabrications detected</span>
          </div>
          <div className="flex items-center gap-1 text-amber-600 text-[9px]">
            <Info className="w-3 h-3" />
            <span>Check marked sections</span>
          </div>
        </div>
      )}
      
      {/* Header Band */}
      <div className="bg-primary-500 px-6 py-5">
        <h2 className="text-white text-2xl font-black tracking-tight">{personalInfo.name || 'Your Name'}</h2>
        {personalInfo.summary && (
          <p className="text-secondary-200 text-[10px] mt-1 line-clamp-2">{personalInfo.summary}</p>
        )}
        <div className="flex flex-wrap gap-3 mt-3">
          {personalInfo.email && (
            <span className="flex items-center gap-1 text-secondary-100 text-[10px]">
              <Mail className="w-3 h-3" />{personalInfo.email}
            </span>
          )}
          {personalInfo.phone && (
            <span className="flex items-center gap-1 text-secondary-100 text-[10px]">
              <Phone className="w-3 h-3" />{personalInfo.phone}
            </span>
          )}
          {personalInfo.location && (
            <span className="flex items-center gap-1 text-secondary-100 text-[10px]">
              <MapPin className="w-3 h-3" />{personalInfo.location}
            </span>
          )}
          {personalInfo.linkedin && (
            <span className="flex items-center gap-1 text-secondary-100 text-[10px]">
              <Link2 className="w-3 h-3" />LinkedIn
            </span>
          )}
          {personalInfo.github && (
            <span className="flex items-center gap-1 text-secondary-100 text-[10px]">
              <GitBranch className="w-3 h-3" />GitHub
            </span>
          )}
          {personalInfo.website && (
            <span className="flex items-center gap-1 text-secondary-100 text-[10px]">
              <Globe className="w-3 h-3" />Portfolio
            </span>
          )}
        </div>
      </div>

      <div className="px-6 py-4 space-y-4">
        {/* Experience */}
        {experience.length > 0 && (
          <section>
            <div className="flex items-center justify-between border-b border-secondary-200 pb-1 mb-2">
              <h3 className="text-primary-700 font-bold uppercase tracking-wider text-[9px]">Experience</h3>
              {getSectionConfidence('experience') && (
                <div className={`flex items-center gap-1 text-[8px] font-bold ${
                  getSectionConfidence('experience')?.status === 'verified' ? 'text-emerald-600' : 'text-amber-600'
                }`}>
                  {getSectionConfidence('experience')?.status === 'verified' ? <ShieldCheck className="w-3 h-3" /> : <AlertTriangle className="w-3 h-3" />}
                  {Math.round((getSectionConfidence('experience')?.score || 0) * 100)}% Confidence
                </div>
              )}
            </div>
            {getSectionFlags('experience').length > 0 && (
              <div className="bg-amber-50 rounded p-1.5 mb-2 border border-amber-100">
                {getSectionFlags('experience').map((flag, idx) => (
                  <p key={idx} className="text-amber-800 text-[8px] flex gap-1 items-start">
                    <span className="font-bold shrink-0">• {flag.issue_type}:</span> {flag.explanation}
                  </p>
                ))}
              </div>
            )}
            {experience.map((exp, i) => (
              <div key={i} className="mb-2">
                <div className="flex justify-between">
                  <span className="font-bold text-heading">{exp.position}</span>
                  <span className="text-muted text-[10px]">{exp.startDate} – {exp.endDate}</span>
                </div>
                <p className="text-primary-600 font-medium text-[10px]">{exp.company}{exp.location ? `, ${exp.location}` : ''}</p>
                <ul className="mt-1 space-y-0.5 pl-3">
                  {exp.description.slice(0, 3).map((d, j) => (
                    <li key={j} className="text-body list-disc list-outside">{d}</li>
                  ))}
                </ul>
              </div>
            ))}
          </section>
        )}

        {/* Education */}
        {education.length > 0 && (
          <section>
            <h3 className="text-primary-700 font-bold uppercase tracking-wider text-[9px] border-b border-secondary-200 pb-1 mb-2">Education</h3>
            {education.map((edu, i) => (
              <div key={i} className="mb-1.5">
                <div className="flex justify-between">
                  <span className="font-bold text-heading">{edu.degree}{edu.field ? ` in ${edu.field}` : ''}</span>
                  <span className="text-muted text-[10px]">{edu.startDate} – {edu.endDate}</span>
                </div>
                <p className="text-primary-600 font-medium text-[10px]">{edu.institution}</p>
              </div>
            ))}
          </section>
        )}

        {/* Skills */}
        {flatSkills.length > 0 && (
          <section>
            <h3 className="text-primary-700 font-bold uppercase tracking-wider text-[9px] border-b border-secondary-200 pb-1 mb-2">Skills</h3>
            <div className="flex flex-wrap gap-1">
              {flatSkills.map((skill, i) => (
                <span key={i} className="px-2 py-0.5 bg-secondary-50 border border-secondary-200 text-primary-700 rounded-md text-[9px] font-medium">
                  {skill}
                </span>
              ))}
            </div>
          </section>
        )}

        {/* Projects */}
        {projects.length > 0 && (
          <section>
            <div className="flex items-center justify-between border-b border-secondary-200 pb-1 mb-2">
              <h3 className="text-primary-700 font-bold uppercase tracking-wider text-[9px]">Projects</h3>
              {getSectionConfidence('projects') && (
                <div className={`flex items-center gap-1 text-[8px] font-bold ${
                  getSectionConfidence('projects')?.status === 'verified' ? 'text-emerald-600' : 'text-amber-600'
                }`}>
                  {getSectionConfidence('projects')?.status === 'verified' ? <ShieldCheck className="w-3 h-3" /> : <AlertTriangle className="w-3 h-3" />}
                  {Math.round((getSectionConfidence('projects')?.score || 0) * 100)}% Confidence
                </div>
              )}
            </div>
            {getSectionFlags('projects').length > 0 && (
              <div className="bg-amber-50 rounded p-1.5 mb-2 border border-amber-100">
                {getSectionFlags('projects').map((flag, idx) => (
                  <p key={idx} className="text-amber-800 text-[8px] flex gap-1 items-start">
                    <span className="font-bold shrink-0">• {flag.issue_type}:</span> {flag.explanation}
                  </p>
                ))}
              </div>
            )}
            {projects.map((proj, i) => (
              <div key={i} className="mb-1.5">
                <span className="font-bold text-heading">{proj.name}</span>
                {proj.technologies.length > 0 && (
                  <span className="text-muted ml-1 text-[9px]">({proj.technologies.join(', ')})</span>
                )}
                <p className="text-body">{proj.description}</p>
              </div>
            ))}
          </section>
        )}

        {/* Empty state */}
        {!personalInfo.name && experience.length === 0 && education.length === 0 && (
          <div className="py-8 text-center text-muted text-xs">
            <p>Fill in your profile to see a live preview.</p>
          </div>
        )}

        {/* Readability & Clarity (System Section) */}
        <div className="mt-8 pt-6 border-t border-dashed border-secondary-300">
          <div className="flex items-center gap-2 mb-4">
            <Sparkles className="w-4 h-4 text-primary-500" />
            <h3 className="text-primary-700 font-black uppercase tracking-widest text-[10px]">Linguistic Impact Analysis</h3>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-4">
              {readability ? (
                <ReadabilityIndicator 
                  score={readability.overall_score} 
                  level={readability.complexity_level} 
                />
              ) : loadingReadability ? (
                <div className="h-16 bg-muted/20 animate-pulse rounded-2xl" />
              ) : null}
            </div>
            
            <div className="space-y-1">
              {readability ? (
                <ReadabilitySuggestions 
                  suggestions={readability.suggestions} 
                />
              ) : loadingReadability ? (
                <div className="space-y-2">
                  <div className="h-4 bg-muted/20 animate-pulse rounded w-3/4" />
                  <div className="h-4 bg-muted/20 animate-pulse rounded w-1/2" />
                </div>
              ) : null}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}