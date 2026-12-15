from django.shortcuts import get_object_or_404

from rest_framework.generics import CreateAPIView,RetrieveAPIView,UpdateAPIView,DestroyAPIView
from rest_framework import authentication
from rest_framework.permissions import IsAuthenticated

from question_management.serializers import QuestionSerializer
from question_management.models import Question


from assesment_management.models import Assesment
from accounts.permissions import IsTutor



class QuestionCreateView(CreateAPIView):

    serializer_class = QuestionSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]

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

    permission_classes = [IsTutor]

    def get_queryset(self):

        return Question.objects.filter(
            assessment__trainer=self.request.user
        )