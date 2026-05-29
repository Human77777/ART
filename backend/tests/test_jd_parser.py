from app.jd_parser import fallback_jd_analysis


def test_fallback_jd_analysis_extracts_skills_and_level():
    analysis = fallback_jd_analysis(
        """
        Company: Acme AI
        Entry level Machine Learning Engineer.
        Required: Python, SQL, Docker, AWS, communication.
        Build backend APIs and analyze data.
        """
    )

    assert "Python" in analysis.required_skills
    assert "SQL" in analysis.required_skills
    assert "AWS" in analysis.required_skills
    assert analysis.experience_level == "Entry Level"
    assert analysis.company_name == "Acme AI"


def test_testing_role_infers_hidden_capability_requirements():
    analysis = fallback_jd_analysis(
        """
        测试开发实习生
        熟悉 Python 或 Java，参与测试工具开发，定位线上稳定性问题，
        与研发团队沟通缺陷修复。
        """
    )

    categories = {capability.category for capability in analysis.capability_requirements}

    assert analysis.job_type == "Testing / QA"
    assert "Testing / QA" in categories
    assert "Automation" in categories
    assert "Performance / Stability" in categories
    assert "Communication" in categories
