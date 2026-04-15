// Live Resume Preview Card
import type { Resume } from '../types/resume';
import { Mail, Phone, MapPin, Globe, GitBranch, Link2 } from 'lucide-react';

interface ResumePreviewProps {
  resume: Resume;
}

export default function ResumePreview({ resume }: ResumePreviewProps) {
  const { personalInfo, experience, education, skills, projects } = resume;
  const flatSkills = Array.isArray(skills)
    ? skills
    : Object.values(skills as Record<string, string[]>).flat();

  return (
    <div className="bg-white shadow-card border border-border rounded-2xl overflow-hidden text-[11px] leading-relaxed font-[Inter] theme-light">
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
            <h3 className="text-primary-700 font-bold uppercase tracking-wider text-[9px] border-b border-secondary-200 pb-1 mb-2">Experience</h3>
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
            <h3 className="text-primary-700 font-bold uppercase tracking-wider text-[9px] border-b border-secondary-200 pb-1 mb-2">Projects</h3>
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
      </div>
    </div>
  );
}