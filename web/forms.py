
from django import forms
from .models import Team


class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ("name", "game", "description")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }
