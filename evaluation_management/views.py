from rest_framework.generics import CreateAPIView,RetrieveAPIView,UpdateAPIView
from rest_framework import authentication, permissions
from rest_framework.exceptions import ValidationError, NotFound

from answer_management.models import Answer

from evaluation_management.models import Evaluation
from evaluation_management.serializers import EvaluationSerializer
from evaluation_management.permissions import IsTutor


class EvaluationCreateView(CreateAPIView):

    serializer_class = EvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]

    permission_classes = [IsTutor]

    def perform_create(self, serializer):

        answer_id = self.kwargs.get('pk')

       # try:
        answer = Answer.objects.get( id=answer_id,question__assessment__trainer=self.request.user)

        # except Answer.DoesNotExist:
        #     raise NotFound(
        #         "Answer not found or you don't have permission to evaluate it."
        #     )

        marks_awarded = serializer.validated_data.get('marks_awarded')

        maximum_marks = answer.question.marks

        # custom logic

        if marks_awarded < 0:
            raise ValidationError(
                "Marks cannot be negative."
            )

        if marks_awarded > maximum_marks:
            raise ValidationError(
                f"Marks cannot exceed {maximum_marks}."
            )

        if Evaluation.objects.filter(answer=answer).exists():
            raise ValidationError(
                "This answer has already been evaluated."
            )

        serializer.save(answer=answer,evaluated_by=self.request.user)

class EvaluationRetrieveUpdateView(RetrieveAPIView,UpdateAPIView):

    serializer_class = EvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]

    permission_classes = [IsTutor]

    http_method_names = [ 'patch']

    def get_queryset(self):

        return Evaluation.objects.filter(evaluated_by=self.request.user)

    def perform_update(self, serializer):

        marks = serializer.validated_data.get('marks_awarded')

        maximum_marks = serializer.instance.answer.question.marks

        if marks is not None:

            if marks < 0:
                raise ValidationError("Marks cannot be negative.")

            if marks > maximum_marks:
                raise ValidationError(
                    f"Marks cannot exceed {maximum_marks}."
                    )

        serializer.save()