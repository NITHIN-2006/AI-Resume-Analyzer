import re
from typing import Optional

from app.core.constants import ATS_WEIGHTS, ACTION_VERBS
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ATSScoringService:
    """
    Deterministic ATS scoring engine. Computes a 0-100 score from hard rules
    applied to parsed resume data + job description — the LLM is never asked
    to produce this number directly. It's only used afterward to explain it.
    """

    def calculate_score(
        self,
        parsed_data: dict,
        raw_text: str,
        job_description: str,
        ai_grammar_issues: Optional[list] = None,
        ai_formatting_issues: Optional[list] = None,
    ) -> dict:
        keyword_result = self._score_keyword_match(parsed_data, job_description)
        grammar_result = self._score_grammar(ai_grammar_issues or [])
        formatting_result = self._score_formatting(ai_formatting_issues or [], raw_text)
        projects_result = self._score_projects(parsed_data)
        experience_result = self._score_experience(parsed_data)
        education_result = self._score_education(parsed_data)
        action_verbs_result = self._score_action_verbs(parsed_data)
        achievements_result = self._score_achievements(parsed_data)

        breakdown = {
            "keyword_match": keyword_result,
            "grammar": grammar_result,
            "formatting": formatting_result,
            "projects": projects_result,
            "experience": experience_result,
            "education": education_result,
            "action_verbs": action_verbs_result,
            "achievements": achievements_result,
        }

        total_score = sum(item["score"] for item in breakdown.values())

        return {
            "total_score": round(total_score),
            "breakdown": breakdown,
            "keyword_match_percent": keyword_result["raw_percent"],
            "missing_keywords": keyword_result["missing_keywords"],
        }

    def _score_keyword_match(self, parsed_data: dict, job_description: str) -> dict:
        """40% weight. Extracts keywords from the JD and checks presence in resume skills/text."""
        weight = ATS_WEIGHTS["keyword_match"]
        jd_lower = job_description.lower()

        jd_keywords = self._extract_keywords(job_description)
        resume_skills = [s.lower() for s in parsed_data.get("skills", [])]

        resume_text_blob = " ".join(
            [str(exp.get("description", "")) for exp in parsed_data.get("experience", [])]
            + [str(proj.get("description", "")) for proj in parsed_data.get("projects", [])]
        ).lower()

        phrase_matched_keywords = set()
        for skill in resume_skills:
            if skill in jd_lower:
                phrase_matched_keywords.update(skill.split())

        matched = set()
        missing = set()
        for kw in jd_keywords:
            if kw in resume_skills or kw in resume_text_blob or kw in phrase_matched_keywords:
                matched.add(kw)
            else:
                missing.add(kw)

        percent = (len(matched) / len(jd_keywords) * 100) if jd_keywords else 0
        score = (percent / 100) * weight

        return {
            "score": round(score, 2),
            "max": weight,
            "raw_percent": round(percent),
            "missing_keywords": sorted(missing),
            "detail": f"{len(matched)}/{len(jd_keywords)} job description keywords found in resume",
        }

    def _score_grammar(self, ai_grammar_issues: list) -> dict:
        """10% weight. Deducts based on number of grammar issues the AI flagged."""
        weight = ATS_WEIGHTS["grammar"]
        issue_count = len(ai_grammar_issues)
        score = max(weight - (issue_count * 2), 0)

        return {
            "score": score,
            "max": weight,
            "detail": f"{issue_count} grammar issue(s) flagged",
        }

    def _score_formatting(self, ai_formatting_issues: list, raw_text: str) -> dict:
        """10% weight. Combines AI-flagged formatting issues with basic structural heuristics."""
        weight = ATS_WEIGHTS["formatting"]
        issue_count = len(ai_formatting_issues)
        length_penalty = 2 if len(raw_text) < 500 else 0
        score = max(weight - (issue_count * 1.5) - length_penalty, 0)

        return {
            "score": round(score, 2),
            "max": weight,
            "detail": f"{issue_count} formatting issue(s) flagged",
        }

    def _score_projects(self, parsed_data: dict) -> dict:
        """10% weight. More projects with descriptions score higher, capped at weight."""
        weight = ATS_WEIGHTS["projects"]
        projects = parsed_data.get("projects", [])
        described = sum(1 for p in projects if p.get("description"))
        score = min((described / 3) * weight, weight) if projects else 0

        return {
            "score": round(score, 2),
            "max": weight,
            "detail": f"{len(projects)} project(s) listed, {described} with descriptions",
        }

    def _score_experience(self, parsed_data: dict) -> dict:
        """15% weight. Based on number of experience entries with substantive descriptions."""
        weight = ATS_WEIGHTS["experience"]
        experience = parsed_data.get("experience", [])
        substantive = sum(1 for e in experience if len(str(e.get("description", ""))) > 50)
        score = min((substantive / 2) * weight, weight) if experience else 0

        return {
            "score": round(score, 2),
            "max": weight,
            "detail": f"{len(experience)} experience entr(y/ies), {substantive} substantive",
        }

    def _score_education(self, parsed_data: dict) -> dict:
        """5% weight. Full marks if at least one education entry exists."""
        weight = ATS_WEIGHTS["education"]
        education = parsed_data.get("education", [])
        score = weight if education else 0

        return {
            "score": score,
            "max": weight,
            "detail": f"{len(education)} education entr(y/ies) found",
        }

    def _score_action_verbs(self, parsed_data: dict) -> dict:
        """5% weight. Checks experience descriptions for strong action verbs."""
        weight = ATS_WEIGHTS["action_verbs"]
        experience = parsed_data.get("experience", [])
        combined_text = " ".join(str(e.get("description", "")) for e in experience).lower()
        verbs_found = sum(1 for verb in ACTION_VERBS if verb in combined_text)
        score = min((verbs_found / 4) * weight, weight)

        return {
            "score": round(score, 2),
            "max": weight,
            "detail": f"{verbs_found} action verb(s) detected",
        }

    def _score_achievements(self, parsed_data: dict) -> dict:
        """5% weight. Full marks if achievements/certificates are listed."""
        weight = ATS_WEIGHTS["achievements"]
        achievements = parsed_data.get("achievements", [])
        certificates = parsed_data.get("certificates", [])
        total = len(achievements) + len(certificates)
        score = min((total / 2) * weight, weight)

        return {
            "score": round(score, 2),
            "max": weight,
            "detail": f"{len(achievements)} achievement(s), {len(certificates)} certificate(s)",
        }

    @staticmethod
    def _extract_keywords(job_description: str) -> set:
        """
        Extracts likely skill/technology keywords from a job description.
        Strips punctuation, filters stopwords, and keeps common tech-pattern tokens
        (e.g. "C++", "Node.js") intact.
        """
        stopwords = {
    "the", "and", "for", "with", "you", "your", "our", "are", "will",
    "have", "has", "this", "that", "from", "who", "about", "into", "using",
    "job", "role", "team", "work", "years", "experience", "skills",
    "ability", "strong", "excellent", "including", "such", "etc",
    "looking", "plus", "good", "knowledge", "understanding", "familiarity",
    "required", "preferred", "responsibilities", "requirements", "we",
    "is", "a", "an", "in", "of", "to", "or", "as", "on", "be", "at",
    "need", "needs", "needed", "want", "wants", "must", "should",
}
        raw_tokens = re.findall(r"[A-Za-z][A-Za-z0-9+.#]*", job_description)
        cleaned = [t.strip(".,;:()").lower() for t in raw_tokens]

        keywords = {
            t for t in cleaned
            if t not in stopwords and len(t) > 2
        }
        return keywords


ats_scoring_service = ATSScoringService()