import os

from django.conf import settings

from google import genai


def evaluate_answer(
    question,
    reference_answer,
    student_answer,
    maximum_marks
):

    api_key = settings.GEMINI_API_KEY

    model = settings.GEMINI_MODEL

    if not api_key:

        raise ValueError("Gemini API key is missing.")

    if not model:

        raise ValueError("Gemini model is not configured.")

    client = genai.Client(
        api_key=api_key
    )

    prompt = f"""
    Evaluate the student's answer.

    Question:
    {question}

    Reference Answer:
    {reference_answer}

    Student Answer:
    {student_answer}

    Maximum Marks: {maximum_marks}

    Evaluate based on correctness, relevance,
    completeness and conceptual understanding.

    Return valid JSON:

    {{
        "marks_awarded": 0,
        "feedback": "Feedback here",
        "reasoning": "Reasoning here"
    }}

    Marks must be between 0 and {maximum_marks}.
    """

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    if not response.text:

        raise ValueError("Empty AI response.")

    return response.text