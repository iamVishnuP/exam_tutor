from django.shortcuts import get_object_or_404


from rest_framework.generics import ListAPIView,CreateAPIView,RetrieveAPIView,UpdateAPIView
from rest_framework import authentication, permissions
from rest_framework.exceptions import ValidationError, PermissionDenied


from datetime import datetime,timedelta
from django.utils import timezone

from submission_management.models import Submission
from submission_management.serializers import SubmissionSerializer
from accounts.permissions import IsStudent

from assesment_management.models import Assesment




class SubmissionListView(ListAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SubmissionSerializer

    def get_queryset(self):

        if self.request.user.role == "student":

            return Submission.objects.filter(student=self.request.user)

        elif self.request.user.role == "tutor":

            return Submission.objects.filter(assessment__trainer=self.request.user)



class SubmissionCreateView(CreateAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = SubmissionSerializer

    def perform_create(self, serializer):

        assessment_id = self.kwargs.get("pk")

        assessment_obj = get_object_or_404(Assesment,id=assessment_id)

        #custom logic

        current_datetime = timezone.localtime()

        exam_start = timezone.make_aware(
            datetime.combine(
                assessment_obj.exam_date,
                assessment_obj.start_time
            )
        )

        exam_end = exam_start + timedelta(
            hours=assessment_obj.duration
        )

        if current_datetime < exam_start:
            raise ValidationError({
                "message": "The assessment has not started yet."
            })

        if current_datetime >= exam_end:
            raise ValidationError({
                "message": "The assessment has already ended."
            })

        

        if Submission.objects.filter(student=self.request.user,assessment=assessment_obj).exists():

            raise ValidationError({
                "message": "You have already started this assessment."
            })

        serializer.save(student=self.request.user, assessment=assessment_obj)


class SubmissionRetrieveView(RetrieveAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = SubmissionSerializer

    def get_queryset(self):

        return Submission.objects.filter(student=self.request.user)



class SubmissionSubmitView(UpdateAPIView):

    serializer_class = SubmissionSerializer

    authentication_classes = [
        authentication.TokenAuthentication
    ]

    permission_classes = [IsStudent]

    http_method_names = ['patch']

    def get_queryset(self):

        return Submission.objects.filter(
            student=self.request.user,
            status='in_progress'
        )

    def perform_update(self, serializer):

        submission = serializer.instance

        if submission.status != 'in_progress':

            raise ValidationError(
                "This submission has already been submitted."
            )

        serializer.save(
            status='submitted',
            submitted_at=timezone.now()
        )