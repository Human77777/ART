import re

from app.schemas import CapabilityRequirement, CapabilityScore, MatchResult


def calculate_match_score(
    resume_text: str,
    required_skills: list[str],
    preferred_skills: list[str] | None = None,
    capability_requirements: list[CapabilityRequirement] | None = None,
) -> MatchResult:
    preferred_skills = preferred_skills or []
    matched = [skill for skill in required_skills if contains_skill(resume_text, skill)]
    missing = [skill for skill in required_skills if skill not in matched]
    preferred_matches = [
        skill for skill in preferred_skills if contains_skill(resume_text, skill)
    ]
    capability_scores = score_capabilities(resume_text, capability_requirements or [])

    if capability_scores:
        total_weight = sum(item.weight for item in capability_scores) or 1
        score = round(
            sum(item.score * item.weight for item in capability_scores) / total_weight,
            2,
        )
    else:
        required_score = (
            len(matched) / len(required_skills) * 85 if required_skills else 60
        )
        preferred_score = (
            len(preferred_matches) / len(preferred_skills) * 15
            if preferred_skills
            else 0
        )
        score = min(round(required_score + preferred_score, 2), 100)

    return MatchResult(
        score=score,
        matched_skills=matched,
        missing_skills=missing,
        preferred_matches=preferred_matches,
        capability_scores=capability_scores,
    )


def contains_skill(text: str, skill: str) -> bool:
    normalized = text.lower()
    pattern = re.escape(skill.lower()).replace("\\ ", r"[\s-]+")
    return bool(re.search(rf"\b{pattern}\b", normalized))


def score_capabilities(
    resume_text: str,
    capability_requirements: list[CapabilityRequirement],
) -> list[CapabilityScore]:
    return [
        score_capability(resume_text, requirement)
        for requirement in capability_requirements
    ]


def score_capability(
    resume_text: str,
    requirement: CapabilityRequirement,
) -> CapabilityScore:
    expected = unique_preserve_order(
        requirement.explicit_requirements
        + requirement.inferred_requirements
        + requirement.evidence_keywords
    )
    matched = [item for item in expected if contains_evidence(resume_text, item)]
    missing = [
        item
        for item in unique_preserve_order(
            requirement.explicit_requirements + requirement.inferred_requirements
        )
        if item not in matched and not contains_evidence(resume_text, item)
    ]

    if expected:
        coverage = len(matched) / len(expected)
    else:
        coverage = 0

    explicit_matches = [
        item for item in requirement.explicit_requirements if contains_evidence(resume_text, item)
    ]
    explicit_bonus = 0.15 if requirement.explicit_requirements and explicit_matches else 0
    score = min(round((coverage + explicit_bonus) * 100, 2), 100)

    return CapabilityScore(
        category=requirement.category,
        score=score,
        matched_evidence=matched,
        missing_requirements=missing,
        weight=requirement.weight,
    )


def contains_evidence(text: str, evidence: str) -> bool:
    if contains_skill(text, evidence):
        return True

    normalized = text.lower()
    tokens = [token for token in re.findall(r"[a-z0-9+#.-]+", evidence.lower()) if len(token) > 2]
    if not tokens:
        return False

    matched_tokens = sum(1 for token in tokens if token in normalized)
    return matched_tokens / len(tokens) >= 0.6


def unique_preserve_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        text = str(item).strip()
        key = text.lower()
        if text and key not in seen:
            seen.add(key)
            result.append(text)
    return result
