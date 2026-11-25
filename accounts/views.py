from django.shortcuts import render
from .models import User


def player_list(request):
    players = User.objects.filter(is_superuser=False).order_by("username")
    return render(request, "accounts/player_list.html", {"players": players})