from decimal import Decimal

from django.utils import timezone
from django.db.models import Sum
from django.shortcuts import get_object_or_404

from rest_framework.generics import (
    ListAPIView,
    CreateAPIView,
    RetrieveAPIView,
    UpdateAPIView
)

from rest_framework import authentication, permissions
from rest_framework.exceptions import ValidationError

from submission_management.models import Submission
from result_management.models import Result
from result_management.serializers import ResultSerializer

from accounts.permissions import IsTutor


class ResultListView(ListAPIView):

    serializer_class = ResultSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):

        if self.request.user.role == 'tutor':

            return Result.objects.filter(
                submission__assessment__trainer=self.request.user
            )

        elif self.request.user.role == 'student':

            return Result.objects.filter(
                submission__student=self.request.user,
                is_published=True
            )

        return Result.objects.none()


class ResultCreateView(CreateAPIView):

    serializer_class = ResultSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]

    def perform_create(self, serializer):

        submission_id = self.kwargs.get('pk')

        # Retrieve submission belonging to this tutor
        submission = get_object_or_404(
            Submission,
            id=submission_id,
            assessment__trainer=self.request.user,
            status='submitted'
        )

        # Check whether a result already exists
        if Result.objects.filter(submission=submission).exists():

            raise ValidationError(
                "A result has already been generated for this submission."
            )

        # Retrieve all answers belonging to the submission
        answers = submission.answers.all()

        for answer in answers:

            if not hasattr(answer, 'evaluation'):
                raise ValidationError("All answers must be evaluated.")

            if answer.evaluation.marks_awarded < 0:
                raise ValidationError("Marks cannot be negative.")

            if answer.evaluation.marks_awarded > answer.question.marks:
                raise ValidationError("Marks cannot exceed maximum question marks.")

        if not answers.exists():

            raise ValidationError(
                "This submission has no answers."
            )

        # Check whether every submitted answer has an evaluation
        if answers.filter(evaluation__isnull=True).exists():

            raise ValidationError(
                "All submitted answers must be evaluated before generating the result."
            )

        # Calculate total marks from unified Evaluation model
        total_marks = answers.aggregate(
            total=Sum('evaluation__marks_awarded')
        )['total']

        if total_marks is None:

            raise ValidationError(
                "Unable to calculate total marks."
            )

        # Calculate maximum marks from all assessment questions
        maximum_marks = submission.assessment.questions.aggregate(
            total=Sum('marks')
        )['total']

        if maximum_marks is None or maximum_marks <= 0:

            raise ValidationError(
                "Cannot generate result because the assessment has no valid maximum marks."
            )

        # Convert values to Decimal for accurate calculation
        total_marks = Decimal(str(total_marks))
        maximum_marks = Decimal(str(maximum_marks))

        # Calculate percentage
        percentage = (
            (total_marks / maximum_marks) * Decimal('100')
        ).quantize(Decimal('0.01'))

        # Create result
        serializer.save(
            submission=submission,
            total_marks=total_marks,
            maximum_marks=maximum_marks,
            percentage=percentage,
            evaluated_by=self.request.user
        )


class ResultRetrieveView(RetrieveAPIView):

    serializer_class = ResultSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):

        if self.request.user.role == 'tutor':

            return Result.objects.filter(
                submission__assessment__trainer=self.request.user
            )

        elif self.request.user.role == 'student':

            return Result.objects.filter(
                submission__student=self.request.user,
                is_published=True
            )

        return Result.objects.none()


class ResultPublishView(UpdateAPIView):

    serializer_class = ResultSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]

    http_method_names = ['patch']

    def get_queryset(self):

        return Result.objects.filter(
            submission__assessment__trainer=self.request.user
        )

    def perform_update(self, serializer):

        if serializer.instance.is_published:

            raise ValidationError(
                "Result is already published."
            )

        serializer.save(
            published_at=timezone.now(),
            is_published=True
        )