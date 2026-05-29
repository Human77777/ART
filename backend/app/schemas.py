from typing import Any

from pydantic import BaseModel, Field


class CapabilityRequirement(BaseModel):
    category: str
    explicit_requirements: list[str] = Field(default_factory=list)
    inferred_requirements: list[str] = Field(default_factory=list)
    evidence_keywords: list[str] = Field(default_factory=list)
    weight: float = 1.0


class JDAnalysis(BaseModel):
    company_name: str = ""
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    experience_level: str = "Not specified"
    job_type: str = "General"
    capability_requirements: list[CapabilityRequirement] = Field(default_factory=list)


class CapabilityScore(BaseModel):
    category: str
    score: float
    matched_evidence: list[str] = Field(default_factory=list)
    missing_requirements: list[str] = Field(default_factory=list)
    weight: float = 1.0


class MatchResult(BaseModel):
    score: float
    matched_skills: list[str]
    missing_skills: list[str]
    preferred_matches: list[str] = Field(default_factory=list)
    capability_scores: list[CapabilityScore] = Field(default_factory=list)


class LLMFeedback(BaseModel):
    summary: str = ""
    resume_improvements: list[str] = Field(default_factory=list)
    suggested_bullets: list[str] = Field(default_factory=list)
    cover_letter: str = ""


class AnalyzeResponse(BaseModel):
    id: int
    file_name: str
    job_summary: str
    cleaned_jd_summary: str = ""
    removed_jd_sections: list[str] = Field(default_factory=list)
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    preferred_matches: list[str]
    capability_scores: list[CapabilityScore]
    jd_analysis: JDAnalysis
    resume_improvements: list[str]
    suggested_bullets: list[str]
    cover_letter: str
    relevant_resume_sections: list[str]
    relevant_resume_evidence: list[str] = Field(default_factory=list)


class HistoryItem(BaseModel):
    id: int
    created_at: str
    file_name: str
    job_summary: str
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]


class AnalysisRecord(AnalyzeResponse):
    created_at: str
    raw_payload: dict[str, Any] = Field(default_factory=dict)
