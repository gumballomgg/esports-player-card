from django.db import models
from django.conf import settings


class Team(models.Model):
    GAME_CHOICES = [
        ("cs2", "CS2"),
        ("dota2", "Dota 2"),
    ]

    name = models.CharField("Название команды", max_length=50)
    game = models.CharField("Игра", max_length=10, choices=GAME_CHOICES)
    description = models.TextField("Описание", blank=True)

    captain = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="captained_teams",
        verbose_name="Капитан"
    )

    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="teams",
        verbose_name="Участники"
    )

    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    def __str__(self):
        return self.name
