from rest_framework import serializers

from django.db.models import Avg

from assesment_management.models import Assesment

from question_management.models import Question

from submission_management.models import Submission

from result_management.models import Result

class AssesmentSerializer(serializers.ModelSerializer):

    question_count=serializers.SerializerMethodField(read_only=True)

    students_attended_count = serializers.SerializerMethodField(read_only=True)

    average_marks = serializers.SerializerMethodField(read_only=True)

    class Meta :

        model= Assesment
        fields='__all__'
        read_only_fields=['id','trainer','end_time','created_at','updated_at']


    def get_question_count(self,obj):

        return Question.objects.filter(assessment=obj).count()

    def get_students_attended_count(self,obj):
         return Submission.objects.filter(assessment=obj,status='submitted').count()

    def get_average_marks(self, obj):

        average = Result.objects.filter(submission__assessment=obj).aggregate(average=Avg('total_marks'))['average']

        return round(average, 2) if average is not None else 0