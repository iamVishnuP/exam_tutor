from rest_framework import serializers
from .models import Evaluation


class EvaluationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Evaluation

        fields = ['id','marks_awarded','feedback', 'evaluated_at']

        read_only_fields = ['id','evaluated_at']