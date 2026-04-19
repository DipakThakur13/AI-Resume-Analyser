from typing import Any

import numpy as np
from openai import OpenAI
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import get_settings


settings = get_settings()


class EmbeddingService:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if self.client:
            response = self.client.embeddings.create(model=settings.embedding_model, input=texts)
            return [item.embedding for item in response.data]
        vectorizer = TfidfVectorizer(stop_words="english")
        vectors = vectorizer.fit_transform(texts)
        return vectors.toarray().tolist()

    def compare(self, resume_text: str, job_description: str) -> dict[str, Any]:
        embeddings = self.embed_texts([resume_text, job_description])
        similarity = float(cosine_similarity(np.array([embeddings[0]]), np.array([embeddings[1]]))[0][0])
        return {
            "match_score": round(similarity * 100, 2),
            "resume_embedding": embeddings[0],
            "jd_embedding": embeddings[1],
        }
