from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.analysis import ResumeAnalysis
from app.schemas.analysis import AnalyzeRequest, AnalysisResponse, ParseResponse, ScoreResponse, UploadResponse
from app.services.embedding_service import EmbeddingService
from app.services.file_service import FileService
from app.services.recommendation_service import RecommendationService
from app.services.resume_parser import ResumeParserService
from app.services.role_prediction_service import RolePredictionService
from app.services.scoring_service import ScoringService


router = APIRouter(prefix="/resumes", tags=["resumes"])

file_service = FileService()
parser_service = ResumeParserService()
embedding_service = EmbeddingService()
role_service = RolePredictionService()
scoring_service = ScoringService()
recommendation_service = RecommendationService()


def _get_record(db: Session, resume_id: str) -> ResumeAnalysis:
    record = db.get(ResumeAnalysis, resume_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume analysis not found.")
    return record


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)) -> UploadResponse:
    content = await file.read()
    file_service.validate_upload(file, len(content))
    stored_filename, destination = file_service.save_upload(file, content)
    record = ResumeAnalysis(
        original_filename=file.filename or stored_filename,
        stored_filename=stored_filename,
        mime_type=file.content_type or "application/octet-stream",
        file_size=len(content),
        upload_path=str(destination),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return UploadResponse(
        id=record.id,
        filename=record.original_filename,
        mime_type=record.mime_type,
        file_size=record.file_size,
        created_at=record.created_at,
    )


@router.post("/{resume_id}/parse", response_model=ParseResponse)
def parse_resume(resume_id: str, db: Session = Depends(get_db)) -> ParseResponse:
    record = _get_record(db, resume_id)
    parsed = parser_service.parse(record.upload_path)

    for field, value in parsed.items():
        setattr(record, field, value)
    db.add(record)
    db.commit()
    db.refresh(record)
    return ParseResponse(
        id=record.id,
        name=record.name,
        email=record.email,
        phone=record.phone,
        education=record.education,
        experience=record.experience,
        skills=record.skills,
        certifications=record.certifications,
        projects=record.projects,
        keywords=record.keywords,
        section_map=record.section_map,
    )


@router.post("/{resume_id}/analyze", response_model=AnalysisResponse)
def analyze_resume(resume_id: str, payload: AnalyzeRequest, db: Session = Depends(get_db)) -> AnalysisResponse:
    record = _get_record(db, resume_id)
    if not record.cleaned_text:
        parsed = parser_service.parse(record.upload_path)
        for field, value in parsed.items():
            setattr(record, field, value)

    comparison = embedding_service.compare(record.cleaned_text or "", payload.job_description)
    jd_skills = sorted(set(parser_service.nlp.extract_skills(payload.job_description)))
    matched_skills = sorted(set(record.skills or []).intersection(jd_skills))
    missing_skills = sorted(set(jd_skills).difference(set(record.skills or [])))
    role_prediction = role_service.predict(record.skills or [], record.experience or [], record.keywords or [])
    score = scoring_service.calculate(
        skills=record.skills or [],
        projects=record.projects or [],
        experience=record.experience or [],
        certifications=record.certifications or [],
        match_score=comparison["match_score"],
        raw_text=record.raw_text or "",
    )
    recommendations = recommendation_service.generate(
        parsed={
            "name": record.name,
            "skills": record.skills or [],
            "experience": record.experience or [],
            "projects": record.projects or [],
            "keywords": record.keywords or [],
        },
        missing_skills=missing_skills,
        predicted_role=role_prediction["predicted_role"],
        match_score=comparison["match_score"],
    )

    record.job_description = payload.job_description
    record.match_score = comparison["match_score"]
    record.resume_embedding = comparison["resume_embedding"]
    record.jd_embedding = comparison["jd_embedding"]
    record.matched_skills = matched_skills
    record.missing_skills = missing_skills
    record.predicted_role = role_prediction["predicted_role"]
    record.role_confidence = role_prediction["role_confidence"]
    record.role_alternatives = role_prediction["role_alternatives"]
    record.resume_score = score["resume_score"]
    record.score_breakdown = score["score_breakdown"]
    record.recommendations = recommendations
    record.improved_bullets = recommendations.get("rewritten_bullets", [])

    db.add(record)
    db.commit()
    db.refresh(record)
    return AnalysisResponse.model_validate(record)


@router.post("/{resume_id}/score", response_model=ScoreResponse)
def score_resume(resume_id: str, db: Session = Depends(get_db)) -> ScoreResponse:
    record = _get_record(db, resume_id)
    if not record.cleaned_text:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Parse the resume before scoring.")
    score = scoring_service.calculate(
        skills=record.skills or [],
        projects=record.projects or [],
        experience=record.experience or [],
        certifications=record.certifications or [],
        match_score=record.match_score,
        raw_text=record.raw_text or "",
    )
    record.resume_score = score["resume_score"]
    record.score_breakdown = score["score_breakdown"]
    db.add(record)
    db.commit()
    return ScoreResponse(**score)


@router.post("/{resume_id}/recommendations")
def generate_recommendations(resume_id: str, db: Session = Depends(get_db)) -> dict:
    record = _get_record(db, resume_id)
    recommendations = recommendation_service.generate(
        parsed={
            "name": record.name,
            "skills": record.skills or [],
            "experience": record.experience or [],
            "projects": record.projects or [],
            "keywords": record.keywords or [],
        },
        missing_skills=record.missing_skills or [],
        predicted_role=record.predicted_role,
        match_score=record.match_score,
    )
    record.recommendations = recommendations
    record.improved_bullets = recommendations.get("rewritten_bullets", [])
    db.add(record)
    db.commit()
    return recommendations


@router.get("/{resume_id}", response_model=AnalysisResponse)
def fetch_analysis(resume_id: str, db: Session = Depends(get_db)) -> AnalysisResponse:
    record = _get_record(db, resume_id)
    return AnalysisResponse.model_validate(record)


@router.delete("/{resume_id}/file", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(resume_id: str, db: Session = Depends(get_db)) -> None:
    record = _get_record(db, resume_id)
    if Path(record.upload_path).exists():
        file_service.delete_upload(record.upload_path)
    db.delete(record)
    db.commit()
