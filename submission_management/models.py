from django.db import models

from accounts.models import User
from assesment_management.models import Assesment


class Submission(models.Model):

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="submissions"
    )

    assessment = models.ForeignKey(
        Assesment,
        on_delete=models.CASCADE,
        related_name="submissions"
    )

    STATUS_CHOICES = [
        ("in_progress", "In Progress"),
        ("submitted", "Submitted"),
    ]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="in_progress"
    )


    created_at = models.DateTimeField(auto_now_add=True)

    submitted_at = models.DateTimeField(null=True,blank=True)

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=["student", "assessment"],
                name="unique_student_assessment_submission"
            )
        ]

    def __str__(self):
        return f"{self.student.username} - {self.assessment.title}"