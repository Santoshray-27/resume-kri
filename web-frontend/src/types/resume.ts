export interface PersonalInfo {
  name: string;
  email: string;
  phone?: string;
  location?: string;
  linkedin?: string;
  github?: string;
  website?: string;
  summary?: string;
}

export interface Education {
  institution: string;
  degree: string;
  field?: string;
  startDate: string;
  endDate: string;
  gpa?: string;
  achievements: string[];
}

export interface Experience {
  company: string;
  position: string;
  location?: string;
  startDate: string;
  endDate: string;
  description: string[];
}

export interface Project {
  name: string;
  description: string;
  technologies: string[];
  link?: string;
  highlights: string[];
  startDate?: string;
  endDate?: string;
}

export interface Certification {
  name: string;
  issuer: string;
  date: string;
  credentialId?: string;
  url?: string;
}

export interface Resume {
  id: string;
  name: string;
  personalInfo: PersonalInfo;
  education: Education[];
  experience: Experience[];
  skills: Record<string, string[]> | string[];
  projects: Project[];
  certifications: Certification[];
  createdAt?: string;
  updatedAt?: string;
  accentColor?: string;
}

export interface TailorRequest {
  resume: Resume;
  jobDescription: string;
  preserveStructure?: boolean;
  targetRole?: string;
}

export interface HallucinationFlag {
  section: string;
  content: string;
  issue_type: string;
  severity: 'low' | 'medium' | 'high';
  explanation: string;
}

export interface HallucinationReport {
  is_hallucinated: boolean;
  confidence_score: number;
  flags: HallucinationFlag[];
  section_scores: { section: string; score: number; status: string }[];
  audit_trail: string;
}

export interface ScoreBreakdown {
  category: string;
  score: number;
  feedback: string;
  action_item: string;
}

export interface ATSScore {
  overall_score: number;
  breakdown: ScoreBreakdown[];
  matched_keywords: string[];
  missing_keywords: string[];
}

export interface ComparisonReport {
  before_score: ATSScore;
  after_score: ATSScore;
  improvement: number;
}

export interface TailorResponse {
  tailoredResume: Resume;
  atsScore: number;
  matchedKeywords: string[];
  missingKeywords: string[];
  suggestions: string[];
  changes: string[];
  hallucinationReport?: HallucinationReport;
  comparisonReport?: ComparisonReport;
}
