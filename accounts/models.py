from django.db import models

from django.contrib.auth.models import AbstractUser

from django.db.models.signals import post_save
from django.core.mail import send_mail
# Create your models here.

class User(AbstractUser):

    phone=models.CharField(max_length=10,unique=True)

    ROLE_CHOICES=(
        ("tutor","tutor"),
        ("student","student")
    )

    role= models.CharField(choices=ROLE_CHOICES,default="student",max_length=200)



# Trainer model
class TutorProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="tutor_profile",
    )
    bio = models.TextField(blank=True,null=True)
    expertise = models.CharField(max_length=255, blank=True)
    experience_years = models.PositiveIntegerField(default=0)
    organization = models.CharField(max_length=255, blank=True,null=True)
    subjects=models.CharField(max_length=200,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"TutorProfile: {self.user.username}"

# Student model

class StudentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )
    bio = models.TextField(blank=True,null=True)
    education = models.CharField(max_length=255, blank=True,null=True)
    skills = models.CharField(max_length=255, blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"StudentProfile: {self.user.username}"


def create_tutor_profile(sender,instance,created,**kwargs):
    if created and instance.role=="tutor":
        TutorProfile.objects.create(user=instance)

def create_student_profile(sender,instance,created,**kwargs):
    if created and instance.role=="student":
        StudentProfile.objects.create(user=instance)

def send_email(sender,instance,created,**kwargs):
    if created and instance.role=='student':
        send_mail(
            "EXAM TUTOR ACCOUNT CREATION INVITATION",
            f"Hey {instance.username}, You have successfully created an account in Exam Tutor.",
            "damodharji.n8n@gmail.com",
            [instance.email]
        )


post_save.connect(create_tutor_profile,sender=User)
post_save.connect(create_student_profile,sender=User)
post_save.connect(send_email,sender=User)




