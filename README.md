# AI Resume Analyzer

A production-style full-stack resume intelligence platform built with `FastAPI`, `SQLAlchemy`, `spaCy`, `OpenAI`, `React`, `TypeScript`, and `Recharts`.

## What it does

- Uploads resume files in `PDF`, `DOC`, and `DOCX`
- Parses structured candidate data including name, email, phone, education, experience, skills, certifications, and projects
- Cleans and preprocesses resume text with a dedicated NLP pipeline
- Extracts keywords and skills with spaCy plus optional `pyresparser` enrichment
- Matches resume content against a job description using embedding similarity and cosine scoring
- Identifies matched and missing skills
- Predicts the strongest-fit job role with a rule-based hybrid model
- Scores the resume out of `100` with category-level breakdowns
- Generates recommendations, bullet rewrites, and summary upgrades with OpenAI when configured
- Stores upload metadata and analysis results in SQLite
- Presents everything in a polished, responsive dashboard

## Architecture

- Frontend: `React + TypeScript + Vite`
- Backend: `FastAPI + SQLAlchemy`
- Database: `SQLite` by default, easily swappable via `DATABASE_URL`
- NLP: `spaCy`, regex extraction, optional `pyresparser`
- Semantic matching: OpenAI embeddings when configured, TF-IDF fallback when no API key is present
- LLM recommendations: OpenAI Responses API with deterministic fallback recommendations

## Folder structure

```text
.
├── backend
│   ├── app
│   │   ├── api/routes
│   │   ├── core
│   │   ├── models
│   │   ├── schemas
│   │   ├── services
│   │   └── utils
│   ├── data
│   ├── uploads
│   ├── requirements.txt
│   └── schema.sql
├── frontend
│   ├── src
│   │   ├── api
│   │   ├── components
│   │   └── types
│   └── package.json
└── README.md
```

## Environment setup

Backend variables in [backend/.env.example](C:/Users/deepa/OneDrive/Documents/New%20project/backend/.env.example):

```env
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5.4-mini
EMBEDDING_MODEL=text-embedding-3-small
DATABASE_URL=sqlite:///./data/resume_analyzer.db
MAX_UPLOAD_SIZE_MB=10
ALLOWED_EXTENSIONS=.pdf,.doc,.docx
CORS_ORIGINS=http://localhost:5173
```

Frontend variables in [frontend/.env.example](C:/Users/deepa/OneDrive/Documents/New%20project/frontend/.env.example):

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## Local setup

### 1. Backend

```bash
cd backend
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

## API endpoints

- `POST /api/v1/resumes/upload`
  - Multipart upload with validation for file type and size
- `POST /api/v1/resumes/{resume_id}/parse`
  - Extracts structured candidate data and stores parsed text
- `POST /api/v1/resumes/{resume_id}/analyze`
  - Accepts a job description and returns match score, gaps, role prediction, score, and recommendations
- `POST /api/v1/resumes/{resume_id}/score`
  - Recalculates the resume score from parsed data
- `POST /api/v1/resumes/{resume_id}/recommendations`
  - Regenerates AI or deterministic recommendations
- `GET /api/v1/resumes/{resume_id}`
  - Fetches the saved analysis
- `DELETE /api/v1/resumes/{resume_id}/file`
  - Deletes the uploaded file and stored analysis record

## Database schema

The SQL definition lives in [backend/schema.sql](C:/Users/deepa/OneDrive/Documents/New%20project/backend/schema.sql). The `resume_analyses` table stores:

- Upload metadata
- Raw and cleaned resume text
- Extracted structured fields
- Match and skill-gap results
- Role prediction
- Resume score and scoring breakdown
- Recommendation payloads
- Embedding vectors
- Timestamps

## AI and NLP pipeline

1. Upload validation checks extension and size before saving the file.
2. Resume text extraction uses `pypdf` for PDF, `docx2txt` for DOCX, and a DOC fallback chain using `textract`, Word automation, or `antiword`.
3. Text cleaning normalizes spacing and special characters.
4. Section parsing groups content into education, experience, certifications, skills, and project blocks.
5. Skill extraction uses a curated catalog with spaCy `PhraseMatcher`.
6. Keyword extraction uses normalized token frequency.
7. Matching computes embeddings for resume and job description, then applies cosine similarity.
8. Skill gap analysis compares detected JD skills with detected resume skills.
9. Role prediction scores the resume against role blueprints.
10. Recommendations are generated via OpenAI or deterministic fallbacks.

## Product notes

- The UI includes loading, empty, and error states.
- Dashboard cards, badges, charts, and rewrite panels are mobile-responsive.
- The backend is modular enough to extend with authentication, recruiter mode, saved reports, and vector storage.
- For richer legacy `.doc` support in deployment, install either `textract`, `antiword`, or provide Microsoft Word automation on Windows hosts.
- For optional resume enrichment, you can add `pyresparser` in environments where its dependency chain is supported.

## OpenAI integration

- Embeddings model default: `text-embedding-3-small`
- Recommendation model default: `gpt-5.4-mini`
- If `OPENAI_API_KEY` is missing, the platform still works with fallback matching and deterministic guidance

## Verification

- Python syntax can be checked with `python -m compileall backend/app`
- Frontend type/build validation can be checked with `npm run build`
