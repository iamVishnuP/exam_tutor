
import json

from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.utils import timezone

from google import genai
from google.genai import types

from ai_evaluation.prompts import build_evaluation_prompt
from ai_evaluation.models import AIEvaluation


class AIServiceError(Exception):
    """Raised when AI evaluation fails."""


def evaluate_answer_with_ai(answer):
    """
    Evaluate a student's answer using Gemini.

    Returns:
        dict: Validated evaluation data.
    """

    api_key = settings.GEMINI_API_KEY

    if not api_key:
        raise AIServiceError("Gemini API key is not configured.")

    question = answer.question

    maximum_marks = Decimal(str(question.marks))

    if maximum_marks <= 0:
        raise AIServiceError("Maximum marks must be greater than zero.")

    if not answer.answer_text or not answer.answer_text.strip():
        raise AIServiceError("Student answer is empty.")

    prompt = build_evaluation_prompt(
        question=question.question_text,
        explanation=question.explanation or "",
        student_answer=answer.answer_text,
        maximum_marks=str(maximum_marks)
    )

    response_schema = {
        "type": "OBJECT",
        "properties": {
            "marks_awarded": {"type": "NUMBER"},
            "maximum_marks": {"type": "NUMBER"},
            "feedback": {"type": "STRING"},
            "reasoning": {"type": "STRING"}
        },
        "required": [
            "marks_awarded",
            "maximum_marks",
            "feedback",
            "reasoning"
        ]
    }

    try:
        client = genai.Client(api_key=api_key)

        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=response_schema,
                    temperature=0.2,
                    max_output_tokens=1000
                )
            )
        finally:
            client.close()

        if not response.text:
            raise AIServiceError("Gemini returned an empty response.")

        result = json.loads(response.text)

        marks = Decimal(str(result["marks_awarded"]))
        returned_maximum = Decimal(str(result["maximum_marks"]))

        if not marks.is_finite() or not returned_maximum.is_finite():
            raise AIServiceError("AI returned non-finite marks.")

        if marks < 0 or marks > maximum_marks:
            raise AIServiceError("AI returned marks outside the allowed range.")

        if returned_maximum != maximum_marks:
            raise AIServiceError("AI returned an incorrect maximum marks value.")

        feedback = result["feedback"]
        reasoning = result["reasoning"]

        if not isinstance(feedback, str) or not isinstance(reasoning, str):
            raise AIServiceError("AI returned invalid feedback or reasoning.")

        return {
            "marks_awarded": marks,
            "maximum_marks": maximum_marks,
            "feedback": feedback,
            "reasoning": reasoning,
            "model_name": settings.GEMINI_MODEL,
            "response_data": result
        }

    except AIServiceError:
        raise

    except (KeyError, ValueError, TypeError, InvalidOperation) as exc:
        raise AIServiceError(
            "Gemini returned an invalid evaluation response."
        ) from exc

    except Exception as exc:
        raise AIServiceError(
            "Gemini evaluation request failed."
        ) from exc

def create_ai_evaluation(answer):

    # Step 1: Get existing evaluation or create a new one
    ai_evaluation, created = AIEvaluation.objects.get_or_create(
        answer=answer,
        defaults={
            "maximum_marks": answer.question.marks,
            "status": "processing"
        }
    )

    # Step 2: Prepare existing record for retry
    if not created:

        ai_evaluation.maximum_marks = answer.question.marks
        ai_evaluation.suggested_marks = None
        ai_evaluation.feedback = None
        ai_evaluation.reasoning = None
        ai_evaluation.error_message = None
        ai_evaluation.response_data = None
        ai_evaluation.model_name = None
        ai_evaluation.evaluated_at = None
        ai_evaluation.status = "processing"
       #ai_evaluation.is_latest = False

        ai_evaluation.save()

    try:

        # Step 3: Get evaluation from Gemini
        evaluation_data = evaluate_answer_with_ai(answer)

        # Step 4: Save the AI evaluation
        ai_evaluation.suggested_marks = evaluation_data["marks_awarded"]
        ai_evaluation.maximum_marks = evaluation_data["maximum_marks"]
        ai_evaluation.feedback = evaluation_data["feedback"]
        ai_evaluation.reasoning = evaluation_data["reasoning"]
        ai_evaluation.model_name = evaluation_data["model_name"]
        ai_evaluation.response_data = evaluation_data["response_data"]

        ai_evaluation.status = "completed"
        #ai_evaluation.is_latest = True
        ai_evaluation.evaluated_at = timezone.now()

        ai_evaluation.save()

        return ai_evaluation

    except Exception as error:

        # Step 5: Record the failed evaluation
        ai_evaluation.status = "failed"
        ai_evaluation.error_message = str(error)
        #ai_evaluation.is_latest = False

        ai_evaluation.save()

        raise