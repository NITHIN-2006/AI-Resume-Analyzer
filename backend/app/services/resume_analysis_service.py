import time
from app.services.ai_service import ai_service, AIServiceError
from app.services.ats_scoring_service import ats_scoring_service
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ResumeAnalysisService:
    """
    Orchestrates the full resume analysis pipeline:
    1. Run a lightweight AI pass to detect grammar/formatting issues
    2. Feed those into the deterministic ATS scoring engine
    3. Run a second AI pass to explain the score + give qualitative feedback
    """

    async def analyze(self, raw_text: str, parsed_data: dict, job_description: str) -> dict:
        start = time.perf_counter()

        # Step 1: grammar/formatting detection (AI, lightweight)
        grammar_formatting = await self._check_grammar_and_formatting(raw_text)

        # Step 2: deterministic scoring (pure Python, no AI)
        score_result = ats_scoring_service.calculate_score(
            parsed_data=parsed_data,
            raw_text=raw_text,
            job_description=job_description,
            ai_grammar_issues=grammar_formatting["grammar_issues"],
            ai_formatting_issues=grammar_formatting["formatting_issues"],
        )

        # Step 3: AI explanation + qualitative feedback (AI, main pass)
        explanation = await self._generate_explanation(raw_text, job_description, score_result)

        elapsed = time.perf_counter() - start
        logger.info("Full resume analysis completed in %.2fs", elapsed)

        return {
            "ats_score": score_result["total_score"],
            "score_breakdown": score_result["breakdown"],
            "keyword_match": score_result["keyword_match_percent"],
            "missing_keywords": score_result["missing_keywords"],
            "grammar": explanation.get("grammar", grammar_formatting["grammar_issues"]),
            "formatting": explanation.get("formatting", grammar_formatting["formatting_issues"]),
            "strengths": explanation.get("strengths", []),
            "weaknesses": explanation.get("weaknesses", []),
            "improved_bullets": explanation.get("improved_bullets", []),
            "recommendations": explanation.get("recommendations", []),
            "score_explanation": explanation.get("score_explanation", ""),
        }

    async def _check_grammar_and_formatting(self, raw_text: str) -> dict:
        prompt = ai_service.load_prompt("grammar_formatting_check", resume_text=raw_text)
        try:
            result = await ai_service.json_generation(prompt, temperature=0.2)
        except AIServiceError as exc:
            logger.warning("Grammar/formatting check failed, defaulting to empty: %s", exc)
            return {"grammar_issues": [], "formatting_issues": []}

        result.setdefault("grammar_issues", [])
        result.setdefault("formatting_issues", [])
        return result

    async def _generate_explanation(self, raw_text: str, job_description: str, score_result: dict) -> dict:
        # Summarize the breakdown compactly rather than dumping the full nested dict —
        # keeps the prompt shorter, which matters a lot on CPU inference speed.
        breakdown_summary = "\n".join(
            f"- {category}: {data['score']}/{data['max']} ({data['detail']})"
            for category, data in score_result["breakdown"].items()
        )
        breakdown_summary += f"\n\nTOTAL SCORE: {score_result['total_score']}/100"

        prompt = ai_service.load_prompt(
            "resume_analysis",
            resume_text=raw_text,
            job_description=job_description,
            score_breakdown=breakdown_summary,
        )

        try:
            return await ai_service.json_generation(prompt, temperature=0.4)
        except AIServiceError as exc:
            logger.error("Explanation generation failed: %s", exc)
            return {}


resume_analysis_service = ResumeAnalysisService()