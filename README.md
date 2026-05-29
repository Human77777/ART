# AI Resume Matcher

AI Resume Matcher is a full-stack AI application that helps job seekers evaluate how well their resume matches a target job description.

The app parses a resume, extracts job requirements, calculates an ATS-style match score, identifies missing skills, and uses DeepSeek or a local Ollama model to generate resume improvements, stronger bullet points, and a tailored cover letter.

## Features

- Resume PDF, DOCX, TXT, and TEX parsing
- Job description analysis
- JD noise filtering for benefits, company overview, compensation, and legal boilerplate
- Explicit and inferred job requirement extraction
- Capability-based scoring with resume evidence
- Skill gap detection
- ATS-style match scoring
- DeepSeek-powered resume suggestions
- Optional local Ollama fallback
- Bilingual UI and language-aware AI output
- ChromaDB-based resume section retrieval
- SQLite analysis history
- React dashboard for previous analyses

## Tech Stack

- Frontend: React, Vite, Tailwind CSS
- Backend: Python, FastAPI
- AI: DeepSeek API, optional Ollama fallback
- Document parsing: PyMuPDF, python-docx
- Database: SQLite
- Vector retrieval: ChromaDB

## Architecture

```mermaid
flowchart LR
    user[User] --> frontend[ReactFrontend]
    frontend --> api[FastAPI]
    api --> parser[ResumeParser]
    api --> jdParser[JDParser]
    parser --> rag[ChromaDBRAG]
    jdParser --> llm[DeepSeekOrOllama]
    rag --> llm
    api --> sqlite[SQLite]
    api --> frontend
```

## Local Setup

### 1. Configure DeepSeek

Create a `.env` file from `.env.example` and set your API key:

```bash
cp .env.example .env

LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_MODEL=deepseek-chat
```

Optional local fallback:

```bash
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.1
```

### 2. Run the Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`.

### 3. Run the Frontend

```bash
cd frontend
npm install
npm run dev
```

The web app runs at `http://localhost:5173`.

## API Endpoints

- `GET /health`
- `POST /api/analyze`
- `GET /api/history`
- `GET /api/history/{analysis_id}`

`POST /api/analyze` accepts `resume_file`, `job_description`, and `language` (`en` or `zh`) as form fields. The response includes match scores, skill gaps, capability-level analysis, resume edits, suggested bullets, and a tailored cover letter.

## Matching Logic

The matcher does more than keyword lookup. It first understands the role type, extracts explicit requirements from the JD, infers hidden requirements for that role, then checks whether the resume contains evidence for each capability category.

Before matching, the backend cleans the JD by removing likely non-requirement sections such as company overview, benefits, compensation, and equal opportunity boilerplate. The result page shows a JD cleaning summary so users can see what content was excluded from matching.

For example, a testing intern role may infer categories such as:

- Programming Language
- Testing / QA
- Automation
- Performance / Stability
- Data Analysis
- Communication

The result includes category-level scores, matched evidence, and missing requirements before generating user-facing resume suggestions and a cover letter. Internal retrieval chunks are not shown in the main UI.

## Environment Variables

Copy `.env.example` if you want to customize defaults:

```bash
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

## Testing

```bash
cd backend
pytest
```

## Security Notes

- Do not commit `.env` or real API keys.
- Use `.env.example` to document required variables.
- Rotate your API key if it was ever copied into a public issue, commit, screenshot, or chat.
- Uploaded resumes and generated analysis data are stored locally under `backend/data/`, which is ignored by Git.

## Resume Bullets

AI Resume Matcher | Python, FastAPI, React, ChromaDB, DeepSeek API, SQLite

- Built a full-stack AI platform that compares resumes with job descriptions and generates ATS-friendly improvement suggestions.
- Implemented JD understanding with explicit requirement extraction, inferred role capabilities, evidence-based scoring, and semantic retrieval.
- Designed a bilingual React dashboard to display match scores, missing skills, capability gaps, improved bullet points, and tailored cover letters.
- Integrated ChromaDB-based retrieval to identify relevant resume sections before generating job-specific recommendations.

## Deployment Notes

The default project uses DeepSeek API, which makes cloud deployment easier than running a local model. If privacy or offline usage is the priority, set `LLM_PROVIDER=ollama` and run Ollama locally.

## License

MIT
