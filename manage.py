#!/usr/bin/env python
"""Командная строка Django: запуск сервера, миграции и так далее."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Не получается импортировать Django. Ты активировал виртуальное окружение "
            "и выполнил pip install -r requirements.txt?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
