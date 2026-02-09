from contextlib import nullcontext

from django.db import models
from django.contrib.auth.models import AbstractUser
from main.models import Group

class User(AbstractUser):
    class ROLE(models.TextChoices):
        ADMIN = 'Admin', 'Admin'
        TEACHER = 'Teacher', 'Teacher'
        STUDENT = 'Student', 'Student'
    role = models.CharField(max_length=20, choices=ROLE.choices, default=ROLE.STUDENT)
    groups = models.ManyToManyField(Group, blank=True)

    def __str__(self):
        return f"{self.username}({self.role})"