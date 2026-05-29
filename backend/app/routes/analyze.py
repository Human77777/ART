from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.database import save_analysis
from app.jd_cleaner import clean_job_description
from app.jd_parser import fallback_jd_analysis, parse_job_description
from app.llm_service import create_llm_client, generate_resume_feedback
from app.matcher import calculate_match_score
from app.rag_service import ResumeRAGService, join_sections
from app.resume_parser import extract_text_from_upload
from app.schemas import AnalyzeResponse

router = APIRouter(prefix="/analyze", tags=["analysis"])


@router.post("", response_model=AnalyzeResponse)
async def analyze_resume(
    resume_file: UploadFile = File(...),
    job_description: str = Form(...),
    language: str = Form("en"),
) -> AnalyzeResponse:
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description is required.")

    resume_text = await extract_text_from_upload(resume_file)
    cleaned_jd = clean_job_description(job_description)
    matching_job_description = cleaned_jd.cleaned_text
    llm = create_llm_client()

    try:
        jd_analysis = parse_job_description(matching_job_description, llm)
    except Exception:
        jd_analysis = fallback_jd_analysis(matching_job_description)

    match_result = calculate_match_score(
        resume_text,
        jd_analysis.required_skills,
        jd_analysis.preferred_skills,
        jd_analysis.capability_requirements,
    )

    rag = ResumeRAGService()
    analysis_key = uuid4().hex
    rag.index_resume(analysis_key, resume_text)
    query = " ".join(
        jd_analysis.required_skills
        + jd_analysis.preferred_skills
        + jd_analysis.responsibilities
        + [
            requirement
            for capability in jd_analysis.capability_requirements
            for requirement in capability.inferred_requirements
        ]
    )
    relevant_sections = rag.query_relevant_sections(
        analysis_key,
        query or matching_job_description,
    )
    resume_context = join_sections(relevant_sections) or resume_text[:5000]

    match_payload = match_result.model_dump()
    match_payload["jd_analysis"] = jd_analysis.model_dump()
    feedback = generate_resume_feedback(
        llm=llm,
        resume_context=resume_context,
        job_description=matching_job_description,
        match_payload=match_payload,
        language=language,
    )

    payload = {
        "id": 0,
        "file_name": resume_file.filename or "resume",
        "job_summary": summarize_job(
            matching_job_description,
            jd_analysis.experience_level,
        ),
        "cleaned_jd_summary": localize_cleaning_summary(
            cleaned_jd.summary,
            len(cleaned_jd.removed_sections),
            language,
        ),
        "removed_jd_sections": cleaned_jd.removed_sections,
        "match_score": match_result.score,
        "matched_skills": match_result.matched_skills,
        "missing_skills": match_result.missing_skills,
        "preferred_matches": match_result.preferred_matches,
        "capability_scores": [
            score.model_dump() for score in match_result.capability_scores
        ],
        "jd_analysis": jd_analysis.model_dump(),
        "resume_improvements": feedback.resume_improvements,
        "suggested_bullets": feedback.suggested_bullets,
        "cover_letter": feedback.cover_letter,
        "relevant_resume_sections": relevant_sections,
        "relevant_resume_evidence": [],
    }
    analysis_id = save_analysis(payload)
    payload["id"] = analysis_id
    return AnalyzeResponse(**payload)


def summarize_job(job_description: str, experience_level: str) -> str:
    first_line = next(
        (line.strip() for line in job_description.splitlines() if line.strip()),
        "Job description",
    )
    summary = first_line[:90]
    if experience_level and experience_level != "Not specified":
        return f"{summary} ({experience_level})"
    return summary


def localize_cleaning_summary(summary: str, removed_count: int, language: str) -> str:
    if not str(language).lower().startswith("zh"):
        return summary
    if removed_count:
        return f"已保留与岗位匹配相关的内容，并移除 {removed_count} 个可能无关的 JD 段落。"
    return "未发现明显无关段落，已使用完整 JD 进行匹配分析。"
