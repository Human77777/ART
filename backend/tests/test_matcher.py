from app.matcher import calculate_match_score
from app.schemas import CapabilityRequirement


def test_calculate_match_score_splits_matched_and_missing_skills():
    result = calculate_match_score(
        "Built Python APIs with SQL and machine learning workflows.",
        required_skills=["Python", "SQL", "AWS"],
        preferred_skills=["Machine Learning", "Docker"],
    )

    assert result.score == 64.17
    assert result.matched_skills == ["Python", "SQL"]
    assert result.missing_skills == ["AWS"]
    assert result.preferred_matches == ["Machine Learning"]


def test_capability_scoring_uses_resume_evidence_not_only_skill_keywords():
    result = calculate_match_score(
        """
        QA Engineer intern who designed JUnit test suite, wrote test plans,
        verified end-to-end stability, resolved performance issues, and
        collaborated with developers to document defects.
        """,
        required_skills=["Python", "Java"],
        capability_requirements=[
            CapabilityRequirement(
                category="Testing / QA",
                explicit_requirements=["Testing theory"],
                inferred_requirements=["Functional testing", "Test case design"],
                evidence_keywords=["JUnit test suite", "QA Engineer", "test plan"],
                weight=1.0,
            ),
            CapabilityRequirement(
                category="Performance / Stability",
                explicit_requirements=["System quality"],
                inferred_requirements=["Performance testing", "End-to-end reliability"],
                evidence_keywords=["performance issues", "end-to-end stability"],
                weight=1.0,
            ),
        ],
    )

    assert result.score > 40
    assert result.capability_scores[0].category == "Testing / QA"
    assert "JUnit test suite" in result.capability_scores[0].matched_evidence
