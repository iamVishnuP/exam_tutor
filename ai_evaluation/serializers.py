from rest_framework import serializers
from ai_evaluation.models import AIEvaluation


class AIEvaluationSerializer(serializers.ModelSerializer):

    class Meta:
        model = AIEvaluation
        fields = "__all__"
        read_only_fields = [
            "id",
            "answer",
            "suggested_marks",
            "maximum_marks",
            "feedback",
            "reasoning",
            "status",
            "model_name",
            "error_message",
            "response_data",
            "created_at",
            "updated_at",
            "evaluated_at",
        ]