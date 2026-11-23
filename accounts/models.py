from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    nickname = models.CharField("Ник", max_length=50)
    is_organizer = models.BooleanField("Организатор турнира", default=False)
    description = models.TextField("Описание", max_length=100, blank=True)
    avatar = models.URLField("Ссылка на аватар", blank=True)