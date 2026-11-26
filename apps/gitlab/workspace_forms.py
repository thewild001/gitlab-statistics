from django import forms

from apps.gitlab.models import Department, GitLabUserRecord, Team, TeamMember


class DepartmentWorkspaceForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ("name", "description")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Nombre del departamento"}),
            "description": forms.Textarea(attrs={"rows": 2, "placeholder": "Descripción (opcional)"}),
        }


class TeamWorkspaceForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["department"].queryset = Department.objects.filter(is_active=True)

    class Meta:
        model = Team
        fields = ("department", "name", "description")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Nombre del equipo"}),
            "description": forms.Textarea(attrs={"rows": 2, "placeholder": "Descripción (opcional)"}),
        }


class TeamMemberWorkspaceForm(forms.ModelForm):
    class Meta:
        model = TeamMember
        fields = ("team", "gitlab_user", "role")
        widgets = {
            "role": forms.TextInput(attrs={"placeholder": "Rol en el equipo (opcional)"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["team"].queryset = Team.objects.filter(is_active=True).select_related("department")
        self.fields["gitlab_user"].queryset = GitLabUserRecord.objects.order_by("username")
