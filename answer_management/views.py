from django.shortcuts import get_object_or_404

from rest_framework.generics import ListAPIView,CreateAPIView,RetrieveAPIView,UpdateAPIView


from rest_framework import authentication
from rest_framework.exceptions import ValidationError

from answer_management.models import Answer
from answer_management.serializers import AnswerSerializer

from submission_management.models import Submission
from accounts.permissions import IsStudent

from question_management.models import Question



class AnswerListView(ListAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = AnswerSerializer

    def get_queryset(self):

        submission_id = self.kwargs.get("pk")

        return Answer.objects.filter(submission_id=submission_id,submission__student=self.request.user)


class AnswerCreateView(CreateAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = AnswerSerializer

    def perform_create(self, serializer):

        submission_id = self.kwargs.get("submission_id")

        question_id = self.kwargs.get("question_id")

        submission_obj = get_object_or_404(
            Submission,
            id=submission_id,
            student=self.request.user
        )

        if submission_obj.status != "in_progress":

            raise ValidationError({"message": "You cannot answer after submitting the assessment."})

        question_obj = get_object_or_404(
            Question,
            id=question_id,
            assessment=submission_obj.assessment
        )

        if Answer.objects.filter(
            submission=submission_obj,
            question=question_obj
        ).exists():

            raise ValidationError(
                {"message": "You have already answered this question."}
            )

        serializer.save(
            submission=submission_obj,
            question=question_obj
        )
        


class AnswerRetrieveUpdateView(RetrieveAPIView, UpdateAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = AnswerSerializer

    def get_queryset(self):

        return Answer.objects.filter(submission_id=self.kwargs.get("submission_id"),submission__student=self.request.user)

    def update(self, request, *args, **kwargs):

        instance = self.get_object()

        if instance.submission.status != "in_progress":
            raise ValidationError(
                {"message": "You cannot modify answers after submission."})

        return super().update(request, *args, **kwargs)