from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    # Когда человек дал согласие на обработку данных (BR-09). Пусто = согласия нет.
    consent_at = models.DateTimeField("Согласие дано", null=True, blank=True)
    # Роль организатора турнира (BR-03). Выдаёт модератор.
    is_organizer = models.BooleanField("Организатор турнира", default=False)
    description = models.TextField("Описание", max_length=100, blank=True)
    avatar_url = models.URLField("Ссылка на аватар", blank=True)