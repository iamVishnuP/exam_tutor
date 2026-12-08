from rest_framework.generics import ListAPIView,CreateAPIView,RetrieveAPIView,UpdateAPIView
from rest_framework import authentication,permissions
from rest_framework.exceptions import ValidationError, NotFound

from datetime import datetime

from django.db.models import Sum

from submission_management.models import Submission
from .models import Result
from .serializers import ResultSerializer
from evaluation_management.permissions  import IsTutor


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

        
class ResultCreateView(CreateAPIView):

    serializer_class = ResultSerializer

    authentication_classes = [authentication.TokenAuthentication]

    permission_classes = [IsTutor]

    def perform_create(self, serializer):

        submission_id = self.kwargs.get('pk')

        # try:
        submission = Submission.objects.get(id=submission_id,assessment__trainer=self.request.user,status='submitted' )

        # except Submission.DoesNotExist:
        #     raise NotFound(
        #         "Submission not found or not accessible."
        #     )

        answers = submission.answers.all()

        if not answers.exists():
            raise ValidationError(
                "This submission has no answers."
            )

        if answers.filter(evaluation__isnull=True).exists():
            raise ValidationError(
                "All answers must be evaluated before generating the result."
            )

        if Result.objects.filter(submission=submission).exists():
             raise ValidationError( "A result has already been generated for this submission.")

        total_marks = answers.aggregate(total=Sum('evaluation__marks_awarded')).get('total') 

        maximum_marks = submission.assessment.questions.aggregate(total=Sum('marks')).get('total')

        if not maximum_marks or maximum_marks <= 0:
             raise ValidationError("Cannot generate result because the assessment has no valid maximum marks.")

        

        percentage = (total_marks / maximum_marks) * 100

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
            published_at=datetime.now(),
            is_published=True
        )      