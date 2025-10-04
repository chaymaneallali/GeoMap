from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    REQUIRED_FIELDS = ['email']

    def save(self, *args, **kwargs):
        if self.pk is None:  # only on creation
            self.is_active = True
        super().save(*args, **kwargs)