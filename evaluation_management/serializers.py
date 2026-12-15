from rest_framework import serializers
from .models import Evaluation


# Manual Tutor Evaluation Serializer
class EvaluationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Evaluation

        fields = [
            'id',
            'answer',
            'evaluation_type',
            'marks_awarded',
            'feedback',
            'reasoning',
            'model_name',
            'evaluated_by',
            'evaluated_at'
        ]

        read_only_fields = [
            'id',
            'answer',
            'evaluation_type',
            'model_name',
            'evaluated_by',
            'evaluated_at'
        ]


# AI Evaluation Serializer
class AIEvaluationSerializer(EvaluationSerializer):

    class Meta(EvaluationSerializer.Meta):

        read_only_fields = [
            'id',
            'answer',
            'evaluation_type',
            'marks_awarded',
            'feedback',
            'reasoning',
            'model_name',
            'evaluated_by',
            'evaluated_at'
        ]