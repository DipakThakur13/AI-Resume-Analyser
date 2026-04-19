export type ExperienceItem = {
  title: string;
  highlights: string[];
};

export type ProjectItem = {
  name: string;
  details: string[];
};

export type RewrittenBullet = {
  original: string;
  improved: string;
};

export type RecommendationPayload = {
  missing_skills?: string[];
  course_suggestions?: string[];
  resume_improvements?: string[];
  professional_summary?: string;
  rewritten_bullets?: RewrittenBullet[];
};

export type Analysis = {
  id: string;
  original_filename: string;
  created_at: string;
  updated_at: string;
  name?: string | null;
  email?: string | null;
  phone?: string | null;
  education: string[];
  experience: ExperienceItem[];
  skills: string[];
  certifications: string[];
  projects: ProjectItem[];
  keywords: string[];
  job_description?: string | null;
  match_score?: number | null;
  missing_skills: string[];
  matched_skills: string[];
  predicted_role?: string | null;
  role_confidence?: number | null;
  role_alternatives: { role: string; confidence: number }[];
  resume_score?: number | null;
  score_breakdown: Record<string, number>;
  recommendations: RecommendationPayload;
  improved_bullets: RewrittenBullet[];
};

export type UploadResponse = {
  id: string;
  filename: string;
  mime_type: string;
  file_size: number;
  created_at: string;
};
