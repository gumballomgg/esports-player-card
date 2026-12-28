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

class TeamApplication(models.Model):
    STATUS_CHOICES = [
        ("pending", "На рассмотрении"),
        ("accepted", "Принята"),
        ("rejected", "Отклонена"),
    ]

    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="applications",
        verbose_name="Команда"
    )

    player = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="team_applications",
        verbose_name="Игрок"
    )

    status = models.CharField(
        "Статус заявки",
        max_length=10,
        choices=STATUS_CHOICES,
        default="pending"
    )

    created_at = models.DateTimeField("Дата подачи", auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["team", "player"],
                name="unique_team_application"
            )
        ]

    def __str__(self):
        return f"{self.player.username} — {self.team.name}"

class Notification(models.Model):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name="Получатель"
    )

    message = models.CharField("Текст уведомления", max_length=255)

    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    is_read = models.BooleanField("Прочитано", default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.recipient.username}: {self.message}"