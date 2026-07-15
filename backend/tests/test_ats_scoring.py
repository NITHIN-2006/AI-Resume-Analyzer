from app.services.ats_scoring_service import ats_scoring_service


def test_keyword_match_full_score_when_all_keywords_present():
    parsed_data = {"skills": ["python", "docker", "aws"], "experience": [], "projects": []}
    result = ats_scoring_service.calculate_score(
        parsed_data=parsed_data,
        raw_text="x" * 600,
        job_description="We need Python, Docker, and AWS experience.",
        ai_grammar_issues=[],
        ai_formatting_issues=[],
    )
    assert result["breakdown"]["keyword_match"]["raw_percent"] == 100


def test_keyword_match_zero_when_no_overlap():
    parsed_data = {"skills": ["cobol"], "experience": [], "projects": []}
    result = ats_scoring_service.calculate_score(
        parsed_data=parsed_data,
        raw_text="x" * 600,
        job_description="We need Python, Docker, and AWS experience.",
        ai_grammar_issues=[],
        ai_formatting_issues=[],
    )
    assert result["breakdown"]["keyword_match"]["raw_percent"] == 0


def test_education_full_marks_when_present():
    parsed_data = {"education": [{"degree": "B.Tech", "institution": "X", "year": "2028"}]}
    result = ats_scoring_service.calculate_score(
        parsed_data=parsed_data,
        raw_text="x" * 600,
        job_description="Generic job description text here.",
        ai_grammar_issues=[],
        ai_formatting_issues=[],
    )
    assert result["breakdown"]["education"]["score"] == 5


def test_education_zero_when_missing():
    parsed_data = {"education": []}
    result = ats_scoring_service.calculate_score(
        parsed_data=parsed_data,
        raw_text="x" * 600,
        job_description="Generic job description text here.",
        ai_grammar_issues=[],
        ai_formatting_issues=[],
    )
    assert result["breakdown"]["education"]["score"] == 0


def test_grammar_score_deducts_per_issue():
    result = ats_scoring_service.calculate_score(
        parsed_data={},
        raw_text="x" * 600,
        job_description="Generic job description.",
        ai_grammar_issues=["issue 1", "issue 2"],
        ai_formatting_issues=[],
    )
    # 10 max - (2 issues * 2) = 6
    assert result["breakdown"]["grammar"]["score"] == 6


def test_total_score_never_exceeds_100():
    parsed_data = {
        "skills": ["python", "docker", "aws"],
        "experience": [{"description": "Built and deployed scalable systems using Python and AWS."}] * 3,
        "projects": [{"description": "desc"}] * 5,
        "education": [{"degree": "B.Tech"}],
        "achievements": ["a1", "a2", "a3"],
        "certificates": ["c1", "c2"],
    }
    result = ats_scoring_service.calculate_score(
        parsed_data=parsed_data,
        raw_text="x" * 1000,
        job_description="Python, Docker, AWS required.",
        ai_grammar_issues=[],
        ai_formatting_issues=[],
    )
    assert result["total_score"] <= 100