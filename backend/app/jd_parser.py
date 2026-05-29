import json
import re
from typing import Any

from app.llm_service import DeepSeekClient, OllamaClient
from app.schemas import CapabilityRequirement, JDAnalysis


COMMON_SKILLS = [
    "Python",
    "Java",
    "JavaScript",
    "TypeScript",
    "React",
    "FastAPI",
    "Django",
    "Flask",
    "SQL",
    "PostgreSQL",
    "SQLite",
    "MongoDB",
    "AWS",
    "Azure",
    "GCP",
    "Docker",
    "Kubernetes",
    "CI/CD",
    "Git",
    "Machine Learning",
    "Deep Learning",
    "NLP",
    "LLM",
    "RAG",
    "Pandas",
    "NumPy",
    "PyTorch",
    "TensorFlow",
    "Data Analysis",
    "REST API",
    "Communication",
]

ROLE_CAPABILITY_TEMPLATES = {
    "testing": [
        CapabilityRequirement(
            category="Programming Language",
            explicit_requirements=["Programming language proficiency"],
            inferred_requirements=["Write maintainable test code", "Read and debug application code"],
            evidence_keywords=["Python", "Java", "JavaScript", "test code", "debug"],
            weight=1.0,
        ),
        CapabilityRequirement(
            category="Testing / QA",
            explicit_requirements=["Software testing"],
            inferred_requirements=["Testing theory", "Functional testing", "Test case design", "Regression testing"],
            evidence_keywords=["QA", "test plan", "test case", "functional test", "regression", "JUnit", "pytest"],
            weight=1.3,
        ),
        CapabilityRequirement(
            category="Automation",
            explicit_requirements=["Automated testing"],
            inferred_requirements=["Automation frameworks", "CI test pipelines", "Tooling for repeatable checks"],
            evidence_keywords=["automation", "automated", "Selenium", "Playwright", "pytest", "JUnit", "CI/CD"],
            weight=1.2,
        ),
        CapabilityRequirement(
            category="Performance / Stability",
            explicit_requirements=["System quality"],
            inferred_requirements=["Performance testing", "Stability monitoring", "End-to-end reliability"],
            evidence_keywords=["performance", "latency", "load test", "stability", "monitoring", "end-to-end"],
            weight=1.0,
        ),
        CapabilityRequirement(
            category="Data Analysis",
            explicit_requirements=["Analyze quality signals"],
            inferred_requirements=["Use data to locate defects", "Summarize trends and failure modes"],
            evidence_keywords=["SQL", "Pandas", "data analysis", "metrics", "log analysis", "dashboard"],
            weight=0.8,
        ),
        CapabilityRequirement(
            category="Communication",
            explicit_requirements=["Cross-functional communication"],
            inferred_requirements=["Document issues clearly", "Work with developers and product teams"],
            evidence_keywords=["communication", "collaborated", "documented", "stakeholder", "customer"],
            weight=0.8,
        ),
    ],
    "ai": [
        CapabilityRequirement(
            category="Machine Learning",
            explicit_requirements=["Machine learning"],
            inferred_requirements=["Model evaluation", "Feature engineering", "Experiment tracking"],
            evidence_keywords=["machine learning", "model", "classification", "evaluation", "scikit-learn"],
            weight=1.2,
        ),
        CapabilityRequirement(
            category="LLM / NLP",
            explicit_requirements=["NLP or LLM systems"],
            inferred_requirements=["Prompting", "Embeddings", "RAG", "Semantic search"],
            evidence_keywords=["NLP", "LLM", "RAG", "embedding", "semantic search", "transformer"],
            weight=1.2,
        ),
        CapabilityRequirement(
            category="Backend / APIs",
            explicit_requirements=["Build AI services"],
            inferred_requirements=["Serve models through APIs", "Handle files and async workflows"],
            evidence_keywords=["FastAPI", "REST API", "Flask", "Django", "backend", "API"],
            weight=1.0,
        ),
    ],
}


def parse_job_description(
    job_description: str,
    llm: DeepSeekClient | OllamaClient,
) -> JDAnalysis:
    fallback = fallback_jd_analysis(job_description)
    prompt = f"""
Extract structured hiring requirements from the job description.
Return strict JSON only with this schema:
{{
  "company_name": "company name if stated, otherwise empty string",
  "required_skills": ["skill"],
  "preferred_skills": ["skill"],
  "responsibilities": ["responsibility"],
  "experience_level": "Entry Level | Mid Level | Senior | Not specified",
  "job_type": "short role type, for example Testing Intern or ML Engineer",
  "capability_requirements": [
    {{
      "category": "Programming Language | Testing / QA | Automation | Performance / Stability | Communication | other",
      "explicit_requirements": ["requirements directly stated in JD"],
      "inferred_requirements": ["requirements implied by this role type even if not stated"],
      "evidence_keywords": ["resume evidence phrases that should count as proof"],
      "weight": 1.0
    }}
  ]
}}

Job description:
{job_description[:7000]}
"""
    data = llm.generate_json(prompt, fallback.model_dump())
    return normalize_jd_analysis(data, fallback)


def fallback_jd_analysis(job_description: str) -> JDAnalysis:
    found = extract_known_skills(job_description)
    required = found[:8]
    preferred = found[8:14]
    responsibilities = extract_responsibilities(job_description)
    job_type = infer_job_type(job_description)
    capabilities = infer_capabilities(job_description, required, preferred, job_type)

    return JDAnalysis(
        company_name=infer_company_name(job_description),
        required_skills=required,
        preferred_skills=preferred,
        responsibilities=responsibilities,
        experience_level=infer_experience_level(job_description),
        job_type=job_type,
        capability_requirements=capabilities,
    )


def extract_known_skills(text: str) -> list[str]:
    normalized = text.lower()
    found: list[str] = []
    for skill in COMMON_SKILLS:
        pattern = re.escape(skill.lower()).replace("\\ ", r"[\s-]+")
        if re.search(rf"\b{pattern}\b", normalized):
            found.append(skill)
    return found


def extract_responsibilities(text: str) -> list[str]:
    lines = [line.strip(" -*\t") for line in text.splitlines() if line.strip()]
    action_lines = [
        line
        for line in lines
        if re.match(r"(?i)^(build|develop|design|analyze|collaborate|implement|create|maintain)", line)
    ]
    return action_lines[:5] or lines[:3]


def infer_experience_level(text: str) -> str:
    lowered = text.lower()
    if any(term in lowered for term in ["senior", "staff", "principal", "5+ years"]):
        return "Senior"
    if any(term in lowered for term in ["mid-level", "3+ years", "2+ years"]):
        return "Mid Level"
    if any(term in lowered for term in ["entry", "intern", "new grad", "0-2 years"]):
        return "Entry Level"
    return "Not specified"


def infer_company_name(text: str) -> str:
    patterns = [
        r"(?im)^\s*Company\s*[:：]\s*(.+)$",
        r"(?im)^\s*公司\s*[:：]\s*(.+)$",
        r"(?im)^\s*Employer\s*[:：]\s*(.+)$",
        r"(?im)^\s*About\s+([A-Z][A-Za-z0-9&.,' -]{2,60})\s*$",
        r"(?im)^\s*关于\s*([^，。,.\n]{2,40})\s*$",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return clean_company_name(match.group(1))
    return ""


def clean_company_name(value: str) -> str:
    cleaned = value.strip(" -:：\t")
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = re.sub(r"(?i)\s+(is hiring|careers|jobs)$", "", cleaned)
    return cleaned[:80]


def infer_job_type(text: str) -> str:
    lowered = text.lower()
    if any(
        term in lowered
        for term in ["test", "qa", "quality assurance", "sdet", "测试", "质量保障"]
    ):
        return "Testing / QA"
    if any(term in lowered for term in ["machine learning", "llm", "nlp", "ai engineer"]):
        return "AI / Machine Learning"
    if any(term in lowered for term in ["frontend", "react", "ui engineer"]):
        return "Frontend Engineering"
    if any(term in lowered for term in ["backend", "api", "server"]):
        return "Backend Engineering"
    if any(term in lowered for term in ["data analyst", "data scientist", "analytics"]):
        return "Data / Analytics"
    return "General"


def infer_capabilities(
    job_description: str,
    required: list[str],
    preferred: list[str],
    job_type: str,
) -> list[CapabilityRequirement]:
    lowered = job_description.lower()
    capabilities: list[CapabilityRequirement] = []

    if "testing" in job_type.lower():
        capabilities.extend(ROLE_CAPABILITY_TEMPLATES["testing"])
    elif "ai" in job_type.lower() or "machine learning" in job_type.lower():
        capabilities.extend(ROLE_CAPABILITY_TEMPLATES["ai"])

    if required or preferred:
        capabilities.insert(
            0,
            CapabilityRequirement(
                category="Required Technical Skills",
                explicit_requirements=required,
                inferred_requirements=preferred,
                evidence_keywords=required + preferred,
                weight=1.2,
            ),
        )

    if not capabilities:
        capabilities.append(
            CapabilityRequirement(
                category="Role Fit",
                explicit_requirements=required or extract_responsibilities(job_description),
                inferred_requirements=["Relevant project or work evidence", "Clear impact and ownership"],
                evidence_keywords=required + preferred + ["project", "built", "designed", "collaborated"],
                weight=1.0,
            )
        )

    if "communication" in lowered and not any(
        capability.category == "Communication" for capability in capabilities
    ):
        capabilities.append(
            CapabilityRequirement(
                category="Communication",
                explicit_requirements=["Communication"],
                inferred_requirements=["Cross-functional collaboration", "Clear documentation"],
                evidence_keywords=["communication", "collaborated", "presented", "documented"],
                weight=0.8,
            )
        )

    return capabilities


def normalize_jd_analysis(data: dict[str, Any], fallback: JDAnalysis) -> JDAnalysis:
    required = unique_clean_list(data.get("required_skills")) or fallback.required_skills
    preferred = unique_clean_list(data.get("preferred_skills")) or fallback.preferred_skills
    responsibilities = (
        unique_clean_list(data.get("responsibilities")) or fallback.responsibilities
    )
    experience_level = str(data.get("experience_level") or fallback.experience_level)
    company_name = str(data.get("company_name") or fallback.company_name).strip()
    job_type = str(data.get("job_type") or fallback.job_type)
    capabilities = normalize_capabilities(data.get("capability_requirements"))
    if not capabilities:
        capabilities = fallback.capability_requirements

    return JDAnalysis(
        company_name=company_name,
        required_skills=required,
        preferred_skills=preferred,
        responsibilities=responsibilities,
        experience_level=experience_level,
        job_type=job_type,
        capability_requirements=capabilities,
    )


def normalize_capabilities(value: Any) -> list[CapabilityRequirement]:
    if not isinstance(value, list):
        return []

    capabilities: list[CapabilityRequirement] = []
    for item in value:
        if not isinstance(item, dict):
            continue
        category = str(item.get("category", "")).strip()
        if not category:
            continue
        try:
            weight = float(item.get("weight", 1.0))
        except (TypeError, ValueError):
            weight = 1.0
        capabilities.append(
            CapabilityRequirement(
                category=category,
                explicit_requirements=unique_clean_list(item.get("explicit_requirements")),
                inferred_requirements=unique_clean_list(item.get("inferred_requirements")),
                evidence_keywords=unique_clean_list(item.get("evidence_keywords")),
                weight=max(weight, 0.1),
            )
        )
    return capabilities


def unique_clean_list(value: Any) -> list[str]:
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            value = [value]
    if not isinstance(value, list):
        return []

    seen: set[str] = set()
    cleaned: list[str] = []
    for item in value:
        text = str(item).strip()
        key = text.lower()
        if text and key not in seen:
            seen.add(key)
            cleaned.append(text)
    return cleaned
