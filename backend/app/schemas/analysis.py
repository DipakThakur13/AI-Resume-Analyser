from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class UploadResponse(BaseModel):
    id: str
    filename: str
    mime_type: str
    file_size: int
    created_at: datetime


class ParseResponse(BaseModel):
    id: str
    name: str | None
    email: str | None
    phone: str | None
    education: list[Any] = Field(default_factory=list)
    experience: list[Any] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    projects: list[Any] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    section_map: dict[str, list[str]] = Field(default_factory=dict)


class AnalyzeRequest(BaseModel):
    job_description: str = Field(min_length=20)


class ScoreResponse(BaseModel):
    resume_score: float
    score_breakdown: dict[str, float]


class AnalysisResponse(BaseModel):
    id: str
    original_filename: str
    created_at: datetime
    updated_at: datetime
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    education: list[Any] = Field(default_factory=list)
    experience: list[Any] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    projects: list[Any] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    job_description: str | None = None
    match_score: float | None = None
    missing_skills: list[str] = Field(default_factory=list)
    matched_skills: list[str] = Field(default_factory=list)
    predicted_role: str | None = None
    role_confidence: float | None = None
    role_alternatives: list[dict[str, Any]] = Field(default_factory=list)
    resume_score: float | None = None
    score_breakdown: dict[str, float] = Field(default_factory=dict)
    recommendations: dict[str, Any] = Field(default_factory=dict)
    improved_bullets: list[dict[str, str]] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
