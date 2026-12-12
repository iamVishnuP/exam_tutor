
from django.db import models

from answer_management.models import Answer


class AIEvaluation(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    answer = models.OneToOneField(
        Answer,
        on_delete=models.CASCADE,
        related_name="ai_evaluation"
    )

    suggested_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True
    )

    maximum_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2
    )

    feedback = models.TextField(
        null=True,
        blank=True
    )

    reasoning = models.TextField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    model_name = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    error_message = models.TextField(
        blank=True,
        null=True
    )

    response_data = models.JSONField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    evaluated_at = models.DateTimeField(
        blank=True,
        null=True
    )

   # is_latest = models.BooleanField(default=True)

    def __str__(self):
        return f"AI Evaluation - Answer {self.answer_id}"
