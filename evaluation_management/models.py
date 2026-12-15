from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings
from answer_management.models import Answer


class Evaluation(models.Model):

    EVALUATION_TYPE = [
        ('ai', 'AI'),
        ('tutor', 'Tutor'),
    ]

    answer = models.OneToOneField(
        Answer,
        on_delete=models.CASCADE,
        related_name='evaluation'
    )

    evaluation_type = models.CharField(
        max_length=10,
        choices=EVALUATION_TYPE
    )

    marks_awarded = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    feedback = models.TextField()

    reasoning = models.TextField(
        blank=True,
        null=True
    )

    model_name = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    evaluated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='evaluations'
    )

    evaluated_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.answer} - {self.evaluation_type}"