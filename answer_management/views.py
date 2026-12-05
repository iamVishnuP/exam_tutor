from django.shortcuts import get_object_or_404

from rest_framework.generics import ListAPIView,CreateAPIView,RetrieveAPIView,UpdateAPIView
from rest_framework import authentication
from rest_framework.exceptions import ValidationError

from answer_management.models import Answer
from answer_management.serializers import AnswerSerializer

from submission_management.models import Submission
from submission_management.permissions import IsStudent

from question_management.models import Question


class AnswerListCreateView(ListAPIView,CreateAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = AnswerSerializer

    def get_queryset(self):

        submission_id = self.kwargs.get("pk")

        return Answer.objects.filter(submission_id=submission_id,submission__student=self.request.user)


    def perform_create(self, serializer):
    
            submission_id = self.kwargs.get("pk")
            submission_obj = get_object_or_404(Submission,id=submission_id,student=self.request.user)
    
            qs_obj= serializer.validated_data.get("question")
            question_id=qs_obj.id
            
            question_obj = get_object_or_404(Question,id=question_id,assessment=submission_obj.assessment)
    
            if Answer.objects.filter(submission=submission_obj,question=question_obj).exists():
                raise ValidationError({"message": "You have already answered this question."})
    
            serializer.save(submission=submission_obj)


    

class AnswerRetrieveUpdateView(RetrieveAPIView,UpdateAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = AnswerSerializer

    def get_queryset(self):

        submission_id = self.kwargs.get("submission_id")

        return Answer.objects.filter(submission_id=submission_id,submission__student=self.request.user)

    