import json
import re
from typing import Any

import requests

from app.config import settings
from app.schemas import LLMFeedback


class OllamaClient:
    def __init__(self, base_url: str | None = None, model: str | None = None) -> None:
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.model = model or settings.ollama_model

    def generate(self, prompt: str, temperature: float = 0.2) -> str:
        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": temperature},
            },
            timeout=90,
        )
        response.raise_for_status()
        return str(response.json().get("response", "")).strip()

    def generate_json(self, prompt: str, fallback: dict[str, Any]) -> dict[str, Any]:
        try:
            raw = self.generate(prompt)
            parsed = parse_json_from_text(raw)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            return fallback
        return fallback


class DeepSeekClient:
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
    ) -> None:
        self.api_key = api_key or settings.deepseek_api_key
        self.base_url = (base_url or settings.deepseek_base_url).rstrip("/")
        self.model = model or settings.deepseek_model

    def generate(self, prompt: str, temperature: float = 0.2) -> str:
        if not self.api_key:
            raise RuntimeError("DEEPSEEK_API_KEY is not configured.")

        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "stream": False,
            },
            timeout=90,
        )
        response.raise_for_status()
        choices = response.json().get("choices", [])
        if not choices:
            return ""
        return str(choices[0].get("message", {}).get("content", "")).strip()

    def generate_json(self, prompt: str, fallback: dict[str, Any]) -> dict[str, Any]:
        try:
            raw = self.generate(prompt)
            parsed = parse_json_from_text(raw)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            return fallback
        return fallback


def create_llm_client() -> "DeepSeekClient | OllamaClient":
    if settings.llm_provider == "ollama":
        return OllamaClient()
    return DeepSeekClient()


def parse_json_from_text(text: str) -> dict[str, Any] | list[Any] | None:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.IGNORECASE).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    match = re.search(r"(\{.*\}|\[.*\])", cleaned, flags=re.DOTALL)
    if not match:
        return None

    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError:
        return None


def generate_resume_feedback(
    llm: DeepSeekClient | OllamaClient,
    resume_context: str,
    job_description: str,
    match_payload: dict[str, Any],
    language: str = "en",
) -> LLMFeedback:
    language = normalize_language(language)
    fallback = build_fallback_feedback(match_payload, language=language)
    output_language = "Chinese" if language == "zh" else "English"
    prompt = f"""
You are an ATS resume strategist and resume editor.
Compare the resume context with the cleaned job description.
Focus on role capability fit, not only keyword overlap.

The user interface language is {output_language}.
All user-facing output values MUST be written in {output_language}.
Do not mix languages except for proper nouns, company names, tool names, and programming languages.

Use the capability scores and missing requirements from the match data.
Use only evidence that appears in the resume context. Do not invent employers,
degrees, dates, tools, metrics, or certifications.

Return strict JSON only with these keys:
- summary: string
- resume_improvements: array of 4-6 specific, user-facing action items.
  Each item should say where to edit and what to add or rewrite.
  Good format: "Projects: Move the QA/testing project higher and add evidence for test planning, JUnit, and stability verification."
- suggested_bullets: array of 4-6 polished resume bullets.
  Each bullet must start with a strong action verb, mention relevant tools/processes,
  and stay truthful. If a metric is useful but absent, use [metric] as a placeholder.
- cover_letter: string
  Write a concise, ready-to-edit cover letter in 3 short paragraphs.
  First identify the target company's name from match_data.jd_analysis.company_name.
  If company_name is non-empty, address the letter to that company and mention it naturally.
  If company_name is empty, use "your team" instead of inventing a company.
  Structure:
  Paragraph 1: state interest in this role and refer to the company's requirements.
  Paragraph 2: match 2-4 job requirements to concrete resume skills or evidence.
  Paragraph 3: close with fit, motivation, and a short note on any important gap as a growth area.
  Do not name a company unless company_name is provided.

Match data:
{json.dumps(match_payload, ensure_ascii=False)}

Resume context:
{resume_context[:5000]}

Job description:
{job_description[:5000]}
"""
    data = llm.generate_json(prompt, fallback)
    return LLMFeedback(
        summary=str(data.get("summary", fallback["summary"])),
        resume_improvements=_as_str_list(
            data.get("resume_improvements", fallback["resume_improvements"])
        ),
        suggested_bullets=_as_str_list(
            data.get("suggested_bullets", fallback["suggested_bullets"])
        ),
        cover_letter=str(data.get("cover_letter", fallback["cover_letter"])),
    )


def build_fallback_feedback_for_language(
    match_payload: dict[str, Any],
    language: str = "en",
) -> dict[str, Any]:
    if normalize_language(language) == "zh":
        return build_chinese_fallback_feedback(match_payload)
    return build_english_fallback_feedback(match_payload)


def build_fallback_feedback(match_payload: dict[str, Any], language: str = "en") -> dict[str, Any]:
    return build_fallback_feedback_for_language(match_payload, language)


def build_english_fallback_feedback(match_payload: dict[str, Any]) -> dict[str, Any]:
    missing = match_payload.get("missing_skills", [])
    matched = match_payload.get("matched_skills", [])
    jd_analysis = match_payload.get("jd_analysis", {})
    company_name = str(jd_analysis.get("company_name", "")).strip()
    required = jd_analysis.get("required_skills", []) or []
    responsibilities = jd_analysis.get("responsibilities", []) or []
    weak_capabilities = [
        item
        for item in match_payload.get("capability_scores", [])
        if float(item.get("score", 0)) < 60
    ]
    missing_text = ", ".join(missing[:5]) or "role-specific keywords"
    matched_text = ", ".join(matched[:5]) or "your strongest relevant skills"
    requirement_text = ", ".join((required + responsibilities)[:4]) or "the role requirements"
    weak_text = ", ".join(item.get("category", "") for item in weak_capabilities[:3])
    weak_text = weak_text or "the lowest-scoring role capabilities"
    company_target = company_name or "your team"
    greeting = f"Dear {company_name} Hiring Team" if company_name else "Dear Hiring Manager"

    return {
        "summary": (
            f"The resume shows evidence for {matched_text}. "
            f"It should better address {missing_text} and strengthen {weak_text}."
        ),
        "resume_improvements": [
            f"Skills: Add or clarify evidence for missing keywords such as {missing_text}.",
            f"Experience/Projects: Move examples related to {matched_text} closer to the top.",
            f"Bullet wording: Rewrite low-evidence areas around {weak_text} with action, tool, and outcome.",
            "Impact: Add measurable results where truthful; use scope, latency, accuracy, users, test coverage, or time saved.",
        ],
        "suggested_bullets": [
            "Built a full-stack AI resume matching platform using FastAPI, React, ChromaDB, and DeepSeek API to compare resumes against job descriptions and generate ATS-friendly recommendations.",
            f"Analyzed role requirements and identified gaps in {missing_text}, producing targeted resume revisions and job-specific application materials.",
            f"Improved resume positioning by emphasizing {matched_text} and rewriting project bullets around measurable technical outcomes.",
        ],
        "cover_letter": (
            f"{greeting},\n\n"
            f"I am excited to apply for this role at {company_target} because the position emphasizes {requirement_text}. "
            "These requirements align with the type of technical work I want to contribute to and grow in.\n\n"
            f"My resume shows relevant evidence in {matched_text}. I would highlight these skills in the application because they directly support the role's stated needs and show that I can contribute with practical, project-based experience.\n\n"
            f"I also noticed that the role values {missing_text}. I am prepared to strengthen these areas quickly while bringing structured problem solving, ownership, and clear communication to {company_target}.\n\n"
            "Sincerely,\nYour Name"
        ),
    }


def build_chinese_fallback_feedback(match_payload: dict[str, Any]) -> dict[str, Any]:
    missing = match_payload.get("missing_skills", [])
    matched = match_payload.get("matched_skills", [])
    jd_analysis = match_payload.get("jd_analysis", {})
    company_name = str(jd_analysis.get("company_name", "")).strip()
    required = jd_analysis.get("required_skills", []) or []
    responsibilities = jd_analysis.get("responsibilities", []) or []
    weak_capabilities = [
        item
        for item in match_payload.get("capability_scores", [])
        if float(item.get("score", 0)) < 60
    ]
    missing_text = "、".join(missing[:5]) or "岗位关键词"
    matched_text = "、".join(matched[:5]) or "已有相关技能"
    requirement_text = "、".join((required + responsibilities)[:4]) or "岗位要求"
    weak_text = "、".join(item.get("category", "") for item in weak_capabilities[:3])
    weak_text = weak_text or "低分能力项"
    company_target = company_name or "贵团队"
    greeting = f"尊敬的 {company_name} 招聘团队：" if company_name else "尊敬的招聘经理："

    return {
        "summary": (
            f"这份简历已经体现了 {matched_text}，但还需要补强 {missing_text}，"
            f"并提升 {weak_text} 的证据呈现。"
        ),
        "resume_improvements": [
            f"技能栏：补充或明确体现 {missing_text}，避免只在项目描述中零散出现。",
            f"项目/经历：把最能证明 {matched_text} 的项目提前展示，并放在更靠上的位置。",
            f"Bullet 写法：围绕 {weak_text} 重写低证据 bullet，补充动作、工具和结果。",
            "影响力：在真实前提下加入可量化结果，例如测试覆盖率、延迟优化、用户规模、节省时间或缺陷发现数量。",
        ],
        "suggested_bullets": [
            "构建基于 FastAPI、React、ChromaDB 和 DeepSeek API 的 AI 简历匹配平台，用于对比简历与岗位描述并生成 ATS 友好的修改建议。",
            f"分析岗位要求并识别 {missing_text} 等能力缺口，生成面向目标岗位的简历修改建议和申请材料。",
            f"通过突出 {matched_text} 并围绕技术结果重写项目 bullet，提升简历与目标岗位的匹配度。",
        ],
        "cover_letter": (
            f"{greeting}\n\n"
            f"我希望申请 {company_target} 的这个岗位，因为岗位要求强调 {requirement_text}，"
            "这与我希望持续投入和成长的技术方向高度相关。\n\n"
            f"我的简历中已经体现了 {matched_text} 等相关能力。"
            "这些经历能够支撑岗位中的核心要求，也说明我具备通过项目实践解决问题、推进交付并与团队协作的能力。\n\n"
            f"同时，我也注意到岗位重视 {missing_text}。我会把这些方向作为后续重点补强内容，"
            f"并希望有机会将已有经验和学习能力带到 {company_target}。\n\n"
            "此致\n敬礼"
        ),
    }


def normalize_language(language: str) -> str:
    return "zh" if str(language).lower().startswith("zh") else "en"


def _as_str_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []
