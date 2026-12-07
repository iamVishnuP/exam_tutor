import os
import django

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "exam_tutor_backend.settings"
)

django.setup()

from django.conf import settings
from google import genai

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Explain what Django REST Framework is in simple terms."
)

print(response.text)