from django.db import models
from django.utils.text import slugify
from django.db.models import Max

from accounts.models import User

# Create your models here.
class Assesment(models.Model):

  title=models.CharField(max_length=200)

  slug=models.SlugField(max_length=220,unique=True,blank=True)

  batch=models.CharField(max_length=200)

  exam_date=models.DateField()

  duration=models.PositiveIntegerField()

  start_time=models.TimeField()

  end_time=models.TimeField()

  trainer=models.ForeignKey(User,on_delete=models.CASCADE,related_name="created_courses")

  created_at = models.DateTimeField(auto_now_add=True)
  
  updated_at = models.DateTimeField(auto_now=True)


  def save(self, *args, **kwargs):

    if not self.slug:

        base_slug = slugify(self.title)

        slug = base_slug

        counter = 1

        while Assesment.objects.filter(
            slug=slug
        ).exclude(pk=self.pk).exists():

            slug = f"{base_slug}-{counter}"

            counter += 1

        self.slug = slug

    super().save(*args, **kwargs)