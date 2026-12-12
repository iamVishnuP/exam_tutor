
from rest_framework.generics import CreateAPIView,RetrieveAPIView
from rest_framework import authentication
from rest_framework.exceptions import NotFound, ValidationError

from answer_management.models import Answer

from ai_evaluation.serializers import AIEvaluationSerializer
from ai_evaluation.models import AIEvaluation
from ai_evaluation.services import create_ai_evaluation

from accounts.permissions   import IsTutor


class AIEvaluationCreateView(CreateAPIView):

    serializer_class = AIEvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]

    permission_classes = [IsTutor]

    def perform_create(self, serializer):

        answer_id = self.kwargs.get("pk")

        try:
            answer = Answer.objects.get(
                id=answer_id,
                question__assessment__trainer=self.request.user
            )
        except Answer.DoesNotExist:
            raise NotFound(
                "Answer not found or you don't have permission to evaluate it."
            )

        try:
            ai_evaluation = create_ai_evaluation(answer)
        except Exception:
            raise ValidationError({
            "error": "AI evaluation failed. Please try again."
        })

        serializer.instance = ai_evaluation



class AIEvaluationRetrieveView(RetrieveAPIView):

    serializer_class = AIEvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]

    permission_classes = [IsTutor]

    def get_queryset(self):

        return AIEvaluation.objects.filter(
            answer__question__assessment__trainer=self.request.user
        )