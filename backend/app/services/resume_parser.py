from pathlib import Path
import re
from typing import Any

from app.services.nlp_pipeline import NLPPipeline
from app.services.text_extractor import TextExtractor


class ResumeParserService:
    def __init__(self) -> None:
        self.text_extractor = TextExtractor()
        self.nlp = NLPPipeline()

    def parse(self, file_path: str) -> dict[str, Any]:
        raw_text = self.text_extractor.extract(Path(file_path))
        cleaned_text = self.nlp.clean_text(raw_text)
        sections = self.nlp.sectionize(cleaned_text)
        skills = self.nlp.extract_skills(cleaned_text)
        parsed = {
            "raw_text": raw_text,
            "cleaned_text": cleaned_text,
            "name": self.extract_name(cleaned_text),
            "email": self.extract_email(cleaned_text),
            "phone": self.extract_phone(cleaned_text),
            "education": self.extract_list_section(sections, "education"),
            "experience": self.extract_experience(sections),
            "skills": skills,
            "certifications": self.extract_list_section(sections, "certifications"),
            "projects": self.extract_projects(sections),
            "keywords": self.nlp.extract_keywords(cleaned_text),
            "section_map": sections,
        }
        return self._enrich_with_pyresparser(parsed, file_path)

    def extract_name(self, text: str) -> str | None:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            return None
        top = lines[0]
        if 1 < len(top.split()) <= 4 and all(part[:1].isupper() for part in top.split() if part):
            return top
        return None

    def extract_email(self, text: str) -> str | None:
        match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
        return match.group(0) if match else None

    def extract_phone(self, text: str) -> str | None:
        match = re.search(r"(\+?\d[\d\s().-]{8,}\d)", text)
        return match.group(0).strip() if match else None

    def extract_list_section(self, sections: dict[str, list[str]], key: str) -> list[str]:
        return [line for line in sections.get(key, []) if len(line) > 3][:8]

    def extract_experience(self, sections: dict[str, list[str]]) -> list[dict[str, Any]]:
        lines = sections.get("experience", [])
        entries: list[dict[str, Any]] = []
        current: dict[str, Any] | None = None
        for line in lines:
            if "|" in line or " at " in line.lower():
                if current:
                    entries.append(current)
                current = {"title": line, "highlights": []}
                continue
            if current is None:
                current = {"title": line, "highlights": []}
                continue
            current["highlights"].append(line)
        if current:
            entries.append(current)
        return entries[:6]

    def extract_projects(self, sections: dict[str, list[str]]) -> list[dict[str, Any]]:
        lines = sections.get("projects", [])
        projects: list[dict[str, Any]] = []
        current: dict[str, Any] | None = None
        for line in lines:
            if len(line.split()) <= 8 and line == line.title():
                if current:
                    projects.append(current)
                current = {"name": line, "details": []}
                continue
            if current is None:
                current = {"name": line[:80], "details": []}
                continue
            current["details"].append(line)
        if current:
            projects.append(current)
        return projects[:6]

    def _enrich_with_pyresparser(self, parsed: dict[str, Any], file_path: str) -> dict[str, Any]:
        try:
            from pyresparser import ResumeParser  # type: ignore

            details = ResumeParser(file_path).get_extracted_data() or {}
        except Exception:
            return parsed

        parsed["name"] = parsed["name"] or details.get("name")
        parsed["email"] = parsed["email"] or details.get("email")
        parsed["phone"] = parsed["phone"] or details.get("mobile_number")
        parsed["skills"] = sorted(set(parsed["skills"]).union(set(details.get("skills") or [])))
        if not parsed["education"] and details.get("degree"):
            parsed["education"] = details["degree"]
        return parsed
