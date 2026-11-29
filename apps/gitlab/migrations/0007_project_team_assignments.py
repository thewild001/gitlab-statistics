import django.conf
import django.db.models.deletion
from django.db import migrations, models
import uuid


class Migration(migrations.Migration):
    dependencies = [
        ("gitlab", "0006_organization_audit_log"),
        migrations.swappable_dependency(django.conf.settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ProjectTeamAssignment",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("is_active", models.BooleanField(default=True)),
                ("assigned_at", models.DateTimeField(auto_now_add=True)),
                ("assigned_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="gitlab_project_team_assignments", to=django.conf.settings.AUTH_USER_MODEL)),
                ("project", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="team_assignments", to="gitlab.gitlabprojectmodel")),
                ("team", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="project_assignments", to="gitlab.team")),
            ],
            options={"ordering": ("project__name", "team__name")},
        ),
        migrations.AddConstraint(
            model_name="projectteamassignment",
            constraint=models.UniqueConstraint(fields=("project", "team"), name="uniq_project_team_assignment"),
        ),
    ]
