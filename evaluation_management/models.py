from django.db import models

from accounts.models import User

from answer_management.models import Answer


class Evaluation(models.Model):

    answer = models.OneToOneField(
        Answer,
        on_delete=models.CASCADE,
        related_name="evaluation"
    )

    evaluated_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="evaluations"
    )

    marks_awarded = models.DecimalField(
        max_digits=6,
        decimal_places=2
    )

    feedback = models.TextField(
        blank=True,
        null=True
    )

    evaluated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Evaluation - {self.answer}"