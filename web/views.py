from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Team, TeamApplication, Notification
from .forms import TeamForm


def home(request):
    """Главная страница."""
    return render(request, "web/home.html")


def team_list(request):
    teams = Team.objects.all().order_by("name")

    paginator = Paginator(teams, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "web/team_list.html", {
        "teams": page_obj,
        "page_obj": page_obj,
    })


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

    can_apply = False

    if request.user.is_authenticated:
        already_applied = TeamApplication.objects.filter(
            team=team,
            player=request.user
        ).exists()

        already_in_team = Team.objects.filter(
            game=team.game,
            members=request.user
        ).exists()

        can_apply = (
            team.captain != request.user
            and not already_in_team
            and not already_applied
        )

    return render(request, "web/team_detail.html", {
        "team": team,
        "can_apply": can_apply,
    })


@login_required
@require_POST
def team_apply(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    if team.captain == request.user:
        messages.error(request, "Ты уже являешься капитаном этой команды.")

    elif team.members.filter(id=request.user.id).exists():
        messages.error(request, "Ты уже состоишь в этой команде.")

    elif Team.objects.filter(
        game=team.game,
        members=request.user
    ).exists():
        messages.error(request, "Ты уже состоишь в команде по этой игре.")

    elif TeamApplication.objects.filter(
        team=team,
        player=request.user
    ).exists():
        messages.error(request, "Ты уже отправлял заявку в эту команду.")

    else:
        TeamApplication.objects.create(
            team=team,
            player=request.user
        )

        Notification.objects.create(
            recipient=team.captain,
            message=f"Игрок {request.user.username} подал заявку в команду {team.name}."
        )

        messages.success(request, "Заявка успешно отправлена!")

    return redirect("web:team_detail", team_id=team.id)


@login_required
def team_applications(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    if team.captain != request.user:
        messages.error(request, "Управлять заявками может только капитан команды.")
        return redirect("web:team_detail", team_id=team.id)

    applications = TeamApplication.objects.filter(
        team=team
    ).select_related("player").order_by("-created_at")

    return render(request, "web/team_applications.html", {
        "team": team,
        "applications": applications,
    })


@login_required
@require_POST
def application_update(request, application_id, action):
    application = get_object_or_404(
        TeamApplication,
        id=application_id,
        team__captain=request.user
    )

    if application.status != "pending":
        messages.error(request, "Эта заявка уже обработана.")

    elif action == "accept":
        already_in_team = Team.objects.filter(
            game=application.team.game,
            members=application.player
        ).exists()

        if already_in_team:
            messages.error(request, "Игрок уже состоит в команде по этой игре.")
        else:
            application.team.members.add(application.player)
            application.status = "accepted"
            application.save(update_fields=["status"])

            Notification.objects.create(
                recipient=application.player,
                message=f"Твою заявку в команду {application.team.name} приняли!"
            )

            messages.success(request, "Игрок принят в команду!")

    elif action == "reject":
        application.status = "rejected"
        application.save(update_fields=["status"])

        Notification.objects.create(
            recipient=application.player,
            message=f"Твою заявку в команду {application.team.name} отклонили."
        )

        messages.success(request, "Заявка отклонена.")

    return redirect("web:team_applications", team_id=application.team.id)


@login_required
def team_edit(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    if team.captain != request.user:
        messages.error(request, "Редактировать команду может только капитан.")
        return redirect("web:team_detail", team_id=team.id)

    if request.method == "POST":
        form = TeamForm(request.POST, instance=team)

        if form.is_valid():
            form.save()
            messages.success(request, "Команда успешно обновлена!")
            return redirect("web:team_detail", team_id=team.id)
    else:
        form = TeamForm(instance=team)

    return render(request, "web/team_edit.html", {
        "form": form,
        "team": team,
    })


@login_required
@require_POST
def team_delete(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    if team.captain != request.user:
        messages.error(request, "Удалить команду может только капитан.")
        return redirect("web:team_detail", team_id=team.id)

    team.delete()
    messages.success(request, "Команда успешно удалена!")

    return redirect("web:team_list")

@login_required
@require_POST
def team_remove_member(request, team_id, user_id):
    team = get_object_or_404(Team, id=team_id)

    if team.captain != request.user:
        messages.error(request, "Исключать участников может только капитан.")

    elif team.captain.id == user_id:
        messages.error(request, "Нельзя исключить капитана команды.")

    elif not team.members.filter(id=user_id).exists():
        messages.error(request, "Такого участника нет в команде.")

    else:
        member = team.members.get(id=user_id)
        team.members.remove(member)

        Notification.objects.create(
            recipient=member,
            message=f"Тебя исключили из команды {team.name}."
        )

        messages.success(request, "Участник исключён из команды.")

    return redirect("web:team_detail", team_id=team.id)