
import json


def build_evaluation_prompt(question, explanation, student_answer, maximum_marks):

    return f"""
You are an expert academic answer evaluator.

Evaluate the student's answer based on the question and reference
information provided below.

QUESTION:
{question}

REFERENCE EXPLANATION:
{explanation or "No reference explanation provided."}

STUDENT ANSWER:
{student_answer}

MAXIMUM MARKS:
{maximum_marks}

EVALUATION INSTRUCTIONS:

1. Understand the question before evaluating the answer.
2. Compare the student's answer with the reference explanation.
3. Evaluate conceptual correctness, factual accuracy, and relevance.
4. Award partial marks for partially correct answers.
5. Do not require the student to use exactly the same wording as
   the reference explanation.
6. Do not penalize correct alternative explanations.
7. Identify important missing or incorrect concepts.
8. Award zero marks for completely irrelevant or incorrect answers.
9. Never award negative marks.
10. Never award more than the maximum marks.
11. Be fair and consistent.

Return ONLY valid JSON in the following structure:

{{
    "marks_awarded": 0,
    "maximum_marks": {maximum_marks},
    "feedback": "Feedback for the student",
    "reasoning": "Explanation of why these marks were awarded"
}}

Do not include Markdown code fences or additional text.
"""
