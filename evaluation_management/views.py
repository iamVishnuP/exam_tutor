from django.shortcuts import get_object_or_404

from rest_framework.generics import (
    CreateAPIView,
    RetrieveUpdateAPIView
)

from rest_framework import authentication
from rest_framework.exceptions import ValidationError

from answer_management.models import Answer
from .models import Evaluation
from .serializers import (
    EvaluationSerializer,
    AIEvaluationSerializer
)
from .services import evaluate_answer

from accounts.permissions import IsTutor

import json


class AIEvaluationView(CreateAPIView):

    serializer_class = AIEvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]

    def perform_create(self, serializer):

        answer_id = self.kwargs['answer_id']

        answer = get_object_or_404(
            Answer,
            id=answer_id,
            submission__assessment__trainer=self.request.user
        )

        if answer.submission.status != 'submitted':
            raise ValidationError(
                "Student has not submitted this assessment."
            )

        if Evaluation.objects.filter(answer=answer).exists():
            raise ValidationError(
                "This answer has already been evaluated."
            )

        try:

            result = evaluate_answer(
                question=answer.question.question_text,

                reference_answer=answer.question.explanation,

                student_answer=answer.answer_text,

                maximum_marks=answer.question.marks
            )

            data = json.loads(result)

            if not isinstance(data, dict):
                raise ValueError("Invalid AI response")

            marks = float(data['marks_awarded'])

            feedback = data['feedback']

            reasoning = data.get('reasoning', '')

            if not isinstance(feedback, str):
                raise ValueError("Invalid feedback")

            if not isinstance(reasoning, str):
                raise ValueError("Invalid reasoning")

        except Exception as e:

            print("AI EVALUATION ERROR:", str(e))

            raise ValidationError(
                        f"AI evaluation failed: {str(e)}")


        if not 0 <= marks <= answer.question.marks:

            raise ValidationError(
                "AI returned invalid marks."
            )

        serializer.save(
            answer=answer,
            evaluation_type='ai',
            marks_awarded=marks,
            feedback=feedback,
            reasoning=reasoning,
            model_name='gemini-3.5-flash-lite',
            evaluated_by=self.request.user
        )


class TutorEvaluationView(CreateAPIView):

    serializer_class = EvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]

    def perform_create(self, serializer):

        answer_id = self.kwargs['answer_id']

        answer = get_object_or_404(
            Answer,
            id=answer_id,
            submission__assessment__trainer=self.request.user
        )

        if answer.submission.status != 'submitted':
            raise ValidationError(
                "Student has not submitted this assessment."
            )

        if Evaluation.objects.filter(answer=answer).exists():
            raise ValidationError(
                "This answer has already been evaluated."
            )

        marks = serializer.validated_data['marks_awarded']

        if marks < 0 or marks > answer.question.marks:
            raise ValidationError(
                "Marks must be between 0 and the maximum marks."
            )

        serializer.save(
            answer=answer,
            evaluation_type='tutor',
            evaluated_by=self.request.user,
            model_name=None
        )


class EvaluationRetrieveUpdateView(RetrieveUpdateAPIView):

    serializer_class = EvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]

    def get_queryset(self):

        return Evaluation.objects.filter(
            answer__submission__assessment__trainer=self.request.user
        )

    def update(self, request, *args, **kwargs):

        instance = self.get_object()

        if instance.evaluation_type == 'ai':
            raise ValidationError(
                "AI evaluations cannot be manually modified."
            )

        return super().update(request, *args, **kwargs)