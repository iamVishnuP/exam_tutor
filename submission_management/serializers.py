from rest_framework import serializers

from submission_management.models import Submission

from assesment_management.models import Assesment
from assesment_management.serializers import AssesmentSerializer


class SubmissionSerializer(serializers.ModelSerializer):

    student = serializers.StringRelatedField(read_only=True)
    assessment = serializers.SerializerMethodField(read_only=True)

    class Meta:

        model = Submission
        fields = '__all__'   
        read_only_fields = [ "id","student","assessment", "status","created_at"]
           
            
            
        

    def get_assessment(self, obj):

        assessment_obj = Assesment.objects.get(id=obj.assessment.id)

        serializer_instance = AssesmentSerializer(assessment_obj)

        return serializer_instance.data