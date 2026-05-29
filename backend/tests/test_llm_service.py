from app.llm_service import (
    DeepSeekClient,
    build_fallback_feedback,
    generate_resume_feedback,
    parse_json_from_text,
)


def test_parse_json_from_markdown_fence():
    assert parse_json_from_text('```json\n{"required_skills": ["Python"]}\n```') == {
        "required_skills": ["Python"]
    }


def test_deepseek_generate_uses_chat_completions(monkeypatch):
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": "ok"}}]}

    def fake_post(url, headers, json, timeout):
        captured["url"] = url
        captured["headers"] = headers
        captured["json"] = json
        captured["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr("app.llm_service.requests.post", fake_post)

    client = DeepSeekClient(
        api_key="test-key",
        base_url="https://api.deepseek.com",
        model="deepseek-chat",
    )

    assert client.generate("hello") == "ok"
    assert captured["url"] == "https://api.deepseek.com/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer test-key"
    assert captured["json"]["model"] == "deepseek-chat"
    assert captured["json"]["messages"][0]["content"] == "hello"


def test_fallback_feedback_is_actionable_and_deepseek_aligned():
    feedback = build_fallback_feedback(
        {
            "matched_skills": ["Python", "JUnit"],
            "missing_skills": ["Performance testing"],
            "jd_analysis": {
                "company_name": "Acme QA",
                "required_skills": ["Python", "JUnit"],
                "responsibilities": ["Build automated tests"],
            },
            "capability_scores": [
                {"category": "Automation", "score": 45},
                {"category": "Communication", "score": 80},
            ],
        }
    )

    assert "Skills:" in feedback["resume_improvements"][0]
    assert "Automation" in feedback["resume_improvements"][2]
    assert "DeepSeek API" in feedback["suggested_bullets"][0]
    assert "Acme QA" in feedback["cover_letter"]
    assert "Build automated tests" in feedback["cover_letter"]
    assert "Performance testing" in feedback["cover_letter"]


def test_chinese_fallback_feedback_outputs_chinese():
    feedback = build_fallback_feedback(
        {
            "matched_skills": ["Python", "JUnit"],
            "missing_skills": ["性能测试"],
            "jd_analysis": {
                "company_name": "Acme Tech",
                "required_skills": ["Python", "测试开发"],
                "responsibilities": ["定位稳定性问题"],
            },
            "capability_scores": [{"category": "Automation", "score": 45}],
        },
        language="zh",
    )

    assert "技能栏" in feedback["resume_improvements"][0]
    assert "Acme Tech" in feedback["cover_letter"]
    assert "定位稳定性问题" in feedback["cover_letter"]


def test_generate_resume_feedback_prompt_requires_chinese_output():
    captured = {}

    class FakeLLM:
        def generate_json(self, prompt, fallback):
            captured["prompt"] = prompt
            return fallback

    generate_resume_feedback(
        llm=FakeLLM(),
        resume_context="Python testing project",
        job_description="Company: Acme Tech\n测试开发实习生",
        match_payload={
            "matched_skills": ["Python"],
            "missing_skills": ["性能测试"],
            "jd_analysis": {"company_name": "Acme Tech"},
        },
        language="zh",
    )

    assert "All user-facing output values MUST be written in Chinese" in captured["prompt"]
