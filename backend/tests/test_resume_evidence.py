from app.resume_evidence import extract_relevant_evidence, latex_to_plain_text


def test_latex_to_plain_text_removes_document_commands():
    plain = latex_to_plain_text(
        r"""
        \documentclass{article}
        \usepackage{geometry}
        \begin{document}
        \section*{Projects}
        \item Served as Lead Developer and QA Engineer for a job offer comparison Android application.
        \end{document}
        """
    )

    assert "documentclass" not in plain
    assert "usepackage" not in plain
    assert "Served as Lead Developer and QA Engineer" in plain


def test_extract_relevant_evidence_returns_user_facing_bullets():
    evidence = extract_relevant_evidence(
        [
            r"""
            \documentclass{article}
            \begin{document}
            \item Served as Lead Developer and QA Engineer for a job offer comparison Android application.
            \item Authored the test plan and reviewed deliverables for consistency.
            \item Built and executed a JUnit test suite.
            \item Resolved performance issues and verified end-to-end application stability.
            \end{document}
            """
        ]
    )

    assert len(evidence) == 4
    assert all("documentclass" not in item for item in evidence)
    assert "Built and executed a JUnit test suite." in evidence
