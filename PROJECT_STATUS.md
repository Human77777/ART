# Project Status

Last updated: 2026-05-29

## Current State

AI Resume Matcher is a full-stack resume and job description matching app.

Current stack:

- Frontend: React, Vite, Tailwind CSS
- Backend: Python, FastAPI
- AI provider: DeepSeek API by default
- Optional fallback: Ollama
- Storage: SQLite
- Retrieval: ChromaDB
- Parsing: PDF, DOCX, TXT, TEX

## Completed Features

- Resume upload for PDF, DOCX, TXT, and TEX.
- Job description input and cleaning.
- JD noise filtering for benefits, company overview, compensation, and legal boilerplate.
- Explicit requirement extraction.
- Inferred capability requirement detection.
- Capability-based scoring instead of simple keyword matching.
- Skill gap detection.
- Category-level match scores.
- DeepSeek-generated resume improvement suggestions.
- DeepSeek-generated ready-to-use resume bullets.
- DeepSeek-generated company-aware cover letter draft.
- Company name extraction from JD when available.
- Chinese / English UI switch.
- AI output follows selected UI language.
- Analysis history saved in SQLite.
- React dashboard for previous analysis records.
- Copy buttons for resume suggestions, bullets, and cover letter.

## Recently Removed / Hidden

- User-facing relevant resume evidence section is hidden.
- Advanced editable LaTeX source panel is hidden.
- Backend no longer calls DeepSeek to generate LaTeX output.
- Unused LaTeX generation service was removed.

## Important Files

- `README.md`: public project documentation.
- `PROJECT_STATUS.md`: this progress note.
- `.env.example`: root backend/AI environment variables.
- `frontend/.env.example`: frontend API base URL example.
- `backend/app/routes/analyze.py`: main analyze API flow.
- `backend/app/jd_cleaner.py`: JD cleanup logic.
- `backend/app/jd_parser.py`: JD structure, company name, and capability inference.
- `backend/app/matcher.py`: scoring logic.
- `backend/app/llm_service.py`: DeepSeek/Ollama client and AI output prompt.
- `frontend/src/i18n.js`: Chinese/English UI translations.
- `frontend/src/components/ResultCard.jsx`: analysis result UI.

## Local Run

Backend:

```bash
cd backend
python -m uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm run dev
```

Open:

```text
http://localhost:5173
```

## Environment

Root `.env` should exist locally but must not be committed.

Example:

```bash
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

## GitHub Upload Notes

Do not upload:

- `.env`
- `frontend/node_modules/`
- `frontend/dist/`
- `backend/data/`
- `backend/.pytest_cache/`
- `.venv/`

These are already ignored in `.gitignore`, but still check before publishing.

Recommended upload method:

- Use GitHub Desktop.
- Add local repository: `C:\Users\刘\Desktop\AI分析简历\ai-resume-matcher`
- Confirm `.env` is not listed in changed files.
- Commit as `Initial commit`.
- Publish repository.

Security note:

- If the DeepSeek API key was ever exposed in a screenshot, chat, or commit, rotate it in the DeepSeek console.

## Latest Verification

Last successful checks:

- Backend tests: `16 passed`
- Frontend build: `npm run build` passed
- Lints: no errors

## Good Next Steps

- Add a sample resume and sample JD under `examples/` with fake data.
- Add screenshots to README.
- Add a short demo video.
- Add deployment instructions for Render/Railway + Vercel.
- Add GitHub Actions for backend tests and frontend build.
- Add optional auth later if turning this into a multi-user product.
