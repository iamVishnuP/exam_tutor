from django.shortcuts import get_object_or_404

from rest_framework.generics import CreateAPIView,RetrieveAPIView,UpdateAPIView,DestroyAPIView
from rest_framework import authentication

from question_management.serializers import QuestionSerializer
from question_management.models import Question
from question_management.permissions import IsAssessmentOwner

from assesment_management.models import Assesment
from assesment_management.permissions import IsOwner



class QuestionCreateView(CreateAPIView):

    serializer_class = QuestionSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsOwner]

    def perform_create(self, serializer):

        assesment_id = self.kwargs.get("pk")

        assesment_object = get_object_or_404(
            Assesment,
            id=assesment_id,
            trainer=self.request.user
        )

        serializer.save(assessment=assesment_object)


class QuestionRetreiveUpdateDeleteView(RetrieveAPIView,UpdateAPIView,DestroyAPIView):

    serializer_class = QuestionSerializer

    authentication_classes = [authentication.TokenAuthentication]

    permission_classes = [IsOwner, IsAssessmentOwner]

    def get_queryset(self):

        return Question.objects.filter(
            assessment__trainer=self.request.user
        )