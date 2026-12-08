from rest_framework import serializers

from result_management.models import Result


class ResultSerializer(serializers.ModelSerializer):

    class Meta:
        model = Result

        fields = '__all__'
           
        read_only_fields = [
            'id',
            'submission',
            'total_marks',
            'maximum_marks',
            'percentage',
            'evaluated_by',
            'published_at',
            'created_at',
            'updated_at',
            'is_published'
        ]