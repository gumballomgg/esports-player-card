from django.shortcuts import get_object_or_404, render
from .models import User

def player_list(request):
    players = User.objects.filter(is_superuser=False).order_by("username")
    return render(request, "accounts/player_list.html", {"players": players})

def player_detail(request, username):
    player = get_object_or_404(User, username=username, is_superuser=False)
    return render(request, "accounts/player_detail.html", {"player": player})