from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    # Когда человек дал согласие на обработку данных (BR-09). Пусто = согласия нет.
    consent_at = models.DateTimeField("Согласие дано", null=True, blank=True)
    # Роль организатора турнира (BR-03). Выдаёт модератор.
    is_organizer = models.BooleanField("Организатор турнира", default=False)
    description = models.TextField("Описание", max_length=100, blank=True)
    avatar_url = models.URLField("Ссылка на аватар", blank=True)
    GAME_CHOICES = [
        ("cs2", "CS2"),
        ("dota2", "Dota 2"),
    ]

    ROLE_CHOICES = [
        ("rifler", "Rifler"),
        ("awper", "AWPer"),
        ("igl", "IGL"),
        ("entry", "Entry"),
        ("lurker", "Lurker"),
        ("carry", "Carry"),
        ("mid", "Mid"),
        ("offlane", "Offlane"),
        ("pos4", "Position 4"),
        ("pos5", "Position 5"),
    ]

    REGION_CHOICES = [
        ("europe", "Europe"),
        ("cis", "CIS"),
        ("north_america", "North America"),
        ("south_america", "South America"),
        ("asia", "Asia"),
        ("other", "Other"),
    ]

    LANGUAGE_CHOICES = [
        ("ru", "Russian"),
        ("en", "English"),
        ("de", "German"),
        ("tr", "Turkish"),
        ("other", "Other"),
    ]

    game = models.CharField("Игра", max_length=10, choices=GAME_CHOICES, blank=True)
    role = models.CharField("Роль", max_length=20, choices=ROLE_CHOICES, blank=True)
    region = models.CharField("Регион", max_length=20, choices=REGION_CHOICES, blank=True)
    language = models.CharField("Язык", max_length=10, choices=LANGUAGE_CHOICES, blank=True)