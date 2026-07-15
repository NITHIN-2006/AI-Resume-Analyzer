import time
from typing import Optional

from app.services.ai_service import ai_service, AIServiceError
from app.database.repositories.interview_repository import InterviewRepository
from app.models.interview_model import InterviewModel
from app.utils.logger import get_logger
from app.services.planner_service import planner_service
from datetime import datetime, timezone
logger = get_logger(__name__)


class InterviewService:
    """
    Orchestrates the mock interview flow:
    start -> generate question -> receive answer -> evaluate -> generate next
    question -> repeat -> final report.
    """

    def __init__(self):
        self.interview_repo = InterviewRepository()

    async def start_interview(
        self,
        user_id: str,
        job_title: str,
        years_of_experience: int,
        job_description: str,
        difficulty: str,
        total_questions: int,
    ) -> dict:
        """Create a new interview session and generate the first question."""
        interview = await self.interview_repo.create_interview(
            user_id, job_title, years_of_experience, job_description, difficulty, total_questions
        )
        interview_id = str(interview["_id"])
        await planner_service.auto_create_interview_event(
    user_id=user_id, interview_id=interview_id, job_title=job_title, event_date=datetime.now(timezone.utc)
)
        first_question = await self._generate_next_question(
            job_title=job_title,
            years_of_experience=years_of_experience,
            job_description=job_description,
            difficulty=difficulty,
            previous_questions=[],
            weak_areas=[],
        )

        await self.interview_repo.append_question_answer(
            interview_id, first_question["question"], None, None
        )

        return {
            "interview_id": interview_id,
            "question": first_question["question"],
            "topic": first_question.get("topic", ""),
            "question_number": 1,
            "total_questions": total_questions,
        }

    async def submit_answer(self, interview_id: str, answer: str) -> dict:
        """
        Evaluate the answer to the most recent unanswered question, store the
        evaluation, then either generate the next question or finalize the
        interview if total_questions has been reached.
        """
        interview = await self.interview_repo.find_by_id(interview_id)
        if interview is None:
            raise ValueError("Interview not found")

        if interview["status"] == "completed":
            raise ValueError("Interview already completed")

        questions = interview["questions"]
        if not questions:
            raise ValueError("No question to answer")

        current_index = len(questions) - 1
        current_question = questions[current_index]

        if current_question.get("answer") is not None:
            raise ValueError("Current question already answered")

        evaluation = await self._evaluate_answer(
            job_title=interview["job_title"],
            question=current_question["question"],
            answer=answer,
        )

        await self._update_current_answer(interview_id, current_index, answer, evaluation)

        updated_interview = await self.interview_repo.find_by_id(interview_id)
        weak_areas = list(set(updated_interview.get("weak_areas", []) + evaluation.get("weaknesses", [])))
        await self.interview_repo.update_weak_areas(interview_id, weak_areas[:10])

        questions_asked = len(questions)
        total_questions = interview["total_questions"]

        if questions_asked >= total_questions:
            final_interview = await self.interview_repo.find_by_id(interview_id)
            report = await self._generate_final_report(final_interview)
            await self.interview_repo.complete_interview(interview_id, report)

            return {
                "interview_id": interview_id,
                "status": "completed",
                "evaluation": evaluation,
                "final_report": report,
            }

        previous_questions = [q["question"] for q in questions]
        next_question = await self._generate_next_question(
            job_title=interview["job_title"],
            years_of_experience=interview["years_of_experience"],
            job_description=interview["job_description"],
            difficulty=interview["difficulty"],
            previous_questions=previous_questions,
            weak_areas=weak_areas,
        )

        await self.interview_repo.append_question_answer(
            interview_id, next_question["question"], None, None
        )

        return {
            "interview_id": interview_id,
            "status": "in_progress",
            "evaluation": evaluation,
            "next_question": next_question["question"],
            "topic": next_question.get("topic", ""),
            "question_number": questions_asked + 1,
            "total_questions": total_questions,
        }

    async def _generate_next_question(
        self,
        job_title: str,
        years_of_experience: int,
        job_description: str,
        difficulty: str,
        previous_questions: list[str],
        weak_areas: list[str],
    ) -> dict:
        prompt = ai_service.load_prompt(
            "interview_question",
            job_title=job_title,
            years_of_experience=years_of_experience,
            difficulty=difficulty,
            job_description=job_description,
            previous_questions="\n".join(f"- {q}" for q in previous_questions) or "None yet",
            weak_areas="\n".join(f"- {w}" for w in weak_areas) or "None identified yet",
        )

        try:
            result = await ai_service.json_generation(prompt, temperature=0.6)
        except AIServiceError as exc:
            logger.error("Question generation failed: %s", exc)
            raise

        result.setdefault("question", "Tell me about a challenging technical problem you solved recently.")
        result.setdefault("topic", "general")
        return result

    async def _evaluate_answer(self, job_title: str, question: str, answer: str) -> dict:
        prompt = ai_service.load_prompt(
            "answer_evaluation",
            job_title=job_title,
            question=question,
            answer=answer,
        )

        try:
            result = await ai_service.json_generation(prompt, temperature=0.3)
        except AIServiceError as exc:
            logger.error("Answer evaluation failed: %s", exc)
            result = {}

        defaults = {
            "technical_score": 0,
            "communication_score": 0,
            "grammar_score": 0,
            "confidence_score": 0,
            "relevance_score": 0,
            "missing_points": [],
            "strengths": [],
            "weaknesses": [],
            "ideal_answer": "",
            "feedback": "Unable to generate feedback for this answer.",
        }
        for key, default_value in defaults.items():
            result.setdefault(key, default_value)

        return result

    async def _generate_final_report(self, interview: dict) -> dict:
        transcript_parts = []
        for i, q in enumerate(interview["questions"], start=1):
            transcript_parts.append(f"Q{i}: {q['question']}")
            transcript_parts.append(f"A{i}: {q.get('answer', '(no answer)')}")
            if q.get("evaluation"):
                transcript_parts.append(f"Evaluation{i}: {q['evaluation'].get('feedback', '')}")

        transcript = "\n".join(transcript_parts)

        prompt = ai_service.load_prompt(
            "final_report",
            job_title=interview["job_title"],
            years_of_experience=interview["years_of_experience"],
            transcript=transcript,
        )

        try:
            report = await ai_service.json_generation(prompt, temperature=0.3)
        except AIServiceError as exc:
            logger.error("Final report generation failed: %s", exc)
            report = {}

        defaults = {
            "overall_score": 0,
            "technical_skills": 0,
            "communication": 0,
            "confidence": 0,
            "problem_solving": 0,
            "leadership": 0,
            "behavioral": 0,
            "knowledge_gaps": [],
            "weak_topics": [],
            "strong_topics": [],
            "learning_resources": [],
            "next_difficulty_recommendation": "Medium",
            "hiring_recommendation": "Maybe",
        }
        for key, default_value in defaults.items():
            report.setdefault(key, default_value)

        return report

    async def _update_current_answer(
        self, interview_id: str, index: int, answer: str, evaluation: dict
    ) -> None:
        """Update the answer/evaluation for a specific question by array index."""
        from bson import ObjectId

        await self.interview_repo.collection.update_one(
            {"_id": ObjectId(interview_id)},
            {
                "$set": {
                    f"questions.{index}.answer": answer,
                    f"questions.{index}.evaluation": evaluation,
                }
            },
        )


interview_service = InterviewService()