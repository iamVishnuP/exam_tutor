from django.db import models

from submission_management.models import Submission
from question_management.models import Question


class Answer(models.Model):

    submission = models.ForeignKey(
        Submission,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    answer_text = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["submission", "question"]

    def __str__(self):
        return f"{self.submission} - {self.question}"