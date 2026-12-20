
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Team
from .forms import TeamForm


def home(request):
    """Главная страница."""
    return render(request, "web/home.html")


def team_list(request):
    teams = Team.objects.all().order_by("name")
    return render(request, "web/team_list.html", {"teams": teams})


@login_required
def team_create(request):
    if request.method == "POST":
        form = TeamForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)
            team.captain = request.user
            team.save()
            team.members.add(request.user)
            return redirect("web:team_detail", team_id=team.id)
    else:
        form = TeamForm()

    return render(request, "web/team_create.html", {"form": form})


def team_detail(request, team_id):
    team = get_object_or_404(Team, id=team_id)
    return render(request, "web/team_detail.html", {"team": team})
