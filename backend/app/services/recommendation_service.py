import json
import re

from openai import OpenAI

from app.core.config import get_settings
from app.utils.skill_catalog import COURSE_SUGGESTIONS


settings = get_settings()


class RecommendationService:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    def generate(self, parsed: dict, missing_skills: list[str], predicted_role: str | None, match_score: float | None) -> dict:
        deterministic = self._deterministic(parsed, missing_skills, predicted_role, match_score)
        if not self.client:
            return deterministic

        prompt = {
            "candidate_name": parsed.get("name"),
            "predicted_role": predicted_role,
            "match_score": match_score,
            "skills": parsed.get("skills", []),
            "missing_skills": missing_skills,
            "experience": parsed.get("experience", []),
            "projects": parsed.get("projects", []),
            "keywords": parsed.get("keywords", []),
        }
        response = self.client.responses.create(
            model=settings.openai_model,
            input=[
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "input_text",
                            "text": (
                                "You are a recruiter-oriented resume coach. Return strict JSON with keys "
                                "resume_improvements, course_suggestions, professional_summary, rewritten_bullets. "
                                "Each recommendation must be concise and practical."
                            ),
                        }
                    ],
                },
                {
                    "role": "user",
                    "content": [{"type": "input_text", "text": json.dumps(prompt)}],
                },
            ],
        )
        try:
            payload = self._extract_json(response.output_text)
            data = json.loads(payload)
            return {
                "missing_skills": missing_skills,
                "course_suggestions": data.get("course_suggestions", deterministic["course_suggestions"]),
                "resume_improvements": data.get("resume_improvements", deterministic["resume_improvements"]),
                "professional_summary": data.get("professional_summary", deterministic["professional_summary"]),
                "rewritten_bullets": data.get("rewritten_bullets", deterministic["rewritten_bullets"]),
            }
        except Exception:
            return deterministic

    def _deterministic(self, parsed: dict, missing_skills: list[str], predicted_role: str | None, match_score: float | None) -> dict:
        bullets = []
        for entry in parsed.get("experience", [])[:3]:
            for line in entry.get("highlights", [])[:1]:
                bullets.append(
                    {
                        "original": line,
                        "improved": self._rewrite_bullet(line, predicted_role),
                    }
                )
        if not bullets:
            bullets.append(
                {
                    "original": "Worked on multiple cross-functional initiatives.",
                    "improved": "Delivered cross-functional initiatives that improved delivery speed, quality, or business impact with clear ownership.",
                }
            )
        courses = [COURSE_SUGGESTIONS[skill] for skill in missing_skills if skill in COURSE_SUGGESTIONS][:4]
        improvements = [
            "Lead every experience bullet with a measurable outcome or business impact.",
            "Bring the most relevant technical skills closer to the top of the resume.",
            "Tighten older or less relevant content so the strongest experience is easier to scan.",
        ]
        if missing_skills:
            improvements.insert(0, f"Add evidence of {', '.join(missing_skills[:4])} through projects, certifications, or delivery examples.")
        summary = (
            f"Results-oriented {predicted_role or 'candidate'} with demonstrated strengths in "
            f"{', '.join(parsed.get('skills', [])[:5]) or 'technical execution'} and a current match score of "
            f"{round(match_score or 0, 1)}% against the target role."
        )
        return {
            "missing_skills": missing_skills,
            "course_suggestions": courses,
            "resume_improvements": improvements,
            "professional_summary": summary,
            "rewritten_bullets": bullets,
        }

    def _rewrite_bullet(self, bullet: str, predicted_role: str | None) -> str:
        cleaned = bullet.strip(" -•")
        if not cleaned:
            return "Delivered measurable impact through focused execution and collaboration."
        return f"Strengthened {predicted_role or 'the target role'} readiness by {cleaned[:1].lower() + cleaned[1:]}, with stronger emphasis on impact, scale, and business outcomes."

    def _extract_json(self, text: str) -> str:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise ValueError("No JSON found in response")
        return match.group(0)
