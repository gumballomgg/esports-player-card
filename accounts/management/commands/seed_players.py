
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Обновляет аватары демонстрационных игроков"

    def handle(self, *args, **options):
        User = get_user_model()

        avatars = {
            "Neo": "https://upload.wikimedia.org/wikipedia/en/c/c6/NeoTheMatrix.jpg",
            "Trinity": "https://upload.wikimedia.org/wikipedia/en/e/ee/TrinityTheMatrix.jpg",
            "Morpheus": "https://upload.wikimedia.org/wikipedia/en/4/46/MorpheusTheMatrix.jpg",
            "Agent Smith": "https://upload.wikimedia.org/wikipedia/en/1/1f/Agent_Smith.jpg",
        }

        updated = 0

        for username, avatar_url in avatars.items():
            user = User.objects.filter(username=username).first()

            if user:
                user.avatar_url = avatar_url
                user.save(update_fields=["avatar_url"])
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(f"Обновлено аватаров: {updated}")
        )
