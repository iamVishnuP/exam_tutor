from django.db import models

from submission_management.models import Submission

from accounts.models import User


class Result(models.Model):

    submission = models.OneToOneField(
        Submission,
        on_delete=models.CASCADE,
        related_name='result'
    )

    total_marks = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    maximum_marks = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )


    EVALUATION_SOURCE_CHOICES = [
    ('tutor', 'Tutor Evaluation'),
    ('ai', 'AI Evaluation')
]

    evaluation_source = models.CharField(
    max_length=10,
    choices=EVALUATION_SOURCE_CHOICES,
    default='tutor'
    )

    evaluated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='published_results'
    )

    is_published = models.BooleanField(default=False)

    published_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Result - {self.submission}"