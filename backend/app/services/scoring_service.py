class ScoringService:
    def calculate(
        self,
        skills: list[str],
        projects: list[dict],
        experience: list[dict],
        certifications: list[str],
        match_score: float | None,
        raw_text: str,
    ) -> dict:
        skills_score = min(len(skills) * 3.4, 30)
        projects_score = min(len(projects) * 6.5, 20)
        experience_score = min(len(experience) * 6.5, 20)
        certifications_score = min(len(certifications) * 5, 10)
        formatting_score = 10 if raw_text and len(raw_text.splitlines()) > 10 else 6
        alignment_score = min((match_score or 0) * 0.1, 10)

        breakdown = {
            "skills": round(skills_score, 2),
            "projects": round(projects_score, 2),
            "experience": round(experience_score, 2),
            "certifications": round(certifications_score, 2),
            "formatting": round(formatting_score, 2),
            "alignment": round(alignment_score, 2),
        }
        total = round(sum(breakdown.values()), 2)
        return {"resume_score": total, "score_breakdown": breakdown}
