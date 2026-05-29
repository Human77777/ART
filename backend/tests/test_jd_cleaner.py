from app.jd_cleaner import clean_job_description


def test_clean_job_description_removes_benefits_and_equal_opportunity_sections():
    result = clean_job_description(
        """
        Software Test Engineer

        Responsibilities
        Build automated test tools and verify end-to-end stability.

        Requirements
        Python, Java, test plans, performance testing, and communication.

        Benefits
        Medical insurance, dental insurance, 401k, and paid time off.

        Equal Opportunity
        We are an equal opportunity employer.
        """
    )

    assert "automated test tools" in result.cleaned_text
    assert "performance testing" in result.cleaned_text
    assert "Medical insurance" not in result.cleaned_text
    assert "equal opportunity employer" not in result.cleaned_text
    assert result.removed_sections == ["Benefits", "Equal Opportunity"]


def test_clean_job_description_falls_back_when_filtering_too_much():
    raw = "Benefits\nMedical insurance and 401k. Python required."
    result = clean_job_description(raw)

    assert result.cleaned_text == raw
    assert result.removed_sections == []
