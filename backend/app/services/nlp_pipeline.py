import re
from collections import Counter

import spacy
from spacy.lang.en.stop_words import STOP_WORDS
from spacy.matcher import PhraseMatcher

from app.utils.skill_catalog import SKILL_CATALOG


class NLPPipeline:
    def __init__(self) -> None:
        self.nlp = spacy.blank("en")
        self.matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")
        self.skills = sorted({skill for group in SKILL_CATALOG.values() for skill in group})
        self.matcher.add("SKILLS", [self.nlp.make_doc(skill) for skill in self.skills])

    def clean_text(self, text: str) -> str:
        text = text.replace("\x00", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{2,}", "\n\n", text)
        return text.strip()

    def normalize_text(self, text: str) -> str:
        cleaned = self.clean_text(text)
        cleaned = re.sub(r"[^a-zA-Z0-9+.#/\n ]", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned)
        return cleaned.lower().strip()

    def extract_skills(self, text: str) -> list[str]:
        doc = self.nlp(self.normalize_text(text))
        matches = self.matcher(doc)
        found = {doc[start:end].text.lower() for _, start, end in matches}
        return sorted(found)

    def extract_keywords(self, text: str, limit: int = 15) -> list[str]:
        doc = self.nlp(self.normalize_text(text))
        tokens = [
            token.text
            for token in doc
            if token.is_alpha and token.text not in STOP_WORDS and len(token.text) > 2
        ]
        counts = Counter(tokens)
        return [word for word, _ in counts.most_common(limit)]

    def sectionize(self, text: str) -> dict[str, list[str]]:
        current = "general"
        sections: dict[str, list[str]] = {current: []}
        aliases = {
            "education": {"education", "academic background"},
            "experience": {"experience", "work experience", "employment history", "professional experience"},
            "projects": {"projects", "project experience"},
            "certifications": {"certifications", "licenses", "certificates"},
            "skills": {"skills", "technical skills", "core competencies"},
            "summary": {"summary", "professional summary", "profile"},
        }
        reverse_lookup = {item: key for key, items in aliases.items() for item in items}

        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            lowered = re.sub(r"[^a-z ]", "", line.lower())
            if lowered in reverse_lookup:
                current = reverse_lookup[lowered]
                sections.setdefault(current, [])
                continue
            sections.setdefault(current, []).append(line)

        return sections
