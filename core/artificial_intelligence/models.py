from django.db import models
from django.contrib.auth import get_user_model

from core.utils.models import BaseModel

User = get_user_model()

class Agent(BaseModel):
    PROVIDERS_CHOICES = [
        ("OPENAI", "OpenAI"),
        ("GROQ", "Groq"),
        ("GEMINI", "Gemini")
    ]

    name = models.CharField(max_length=64)
    system_prompt = models.TextField()
    opensearch_index = models.TextField(null=True)
    tools = models.JSONField(default=list)
    provider = models.CharField(max_length=64, choices=PROVIDERS_CHOICES)

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Agent - {self.name}"
