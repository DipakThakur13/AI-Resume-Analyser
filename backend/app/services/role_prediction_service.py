from app.utils.skill_catalog import ROLE_BLUEPRINTS


class RolePredictionService:
    def predict(self, skills: list[str], experience: list[dict], keywords: list[str]) -> dict:
        skill_set = set(skill.lower() for skill in skills)
        experience_bonus = min(len(experience) / 6, 1)
        results = []

        for role, blueprint in ROLE_BLUEPRINTS.items():
            matched = skill_set.intersection(set(blueprint["skills"]))
            skill_score = len(matched) / max(len(blueprint["skills"]), 1)
            keyword_overlap = len(skill_set.intersection(set(keywords))) / max(len(keywords), 1)
            score = (skill_score * 0.72) + (experience_bonus * blueprint["experience_weight"]) + (keyword_overlap * 0.1)
            results.append(
                {
                    "role": role,
                    "confidence": round(score * 100, 2),
                    "matched_skills": sorted(matched),
                }
            )

        ranked = sorted(results, key=lambda item: item["confidence"], reverse=True)
        top = ranked[0] if ranked else {"role": "Generalist", "confidence": 0}
        return {
            "predicted_role": top["role"],
            "role_confidence": top["confidence"],
            "role_alternatives": ranked[:3],
        }
