import django.db.models.deletion
from django.db import migrations, models
import uuid


class Migration(migrations.Migration):
    dependencies = [
        ("gitlab", "0007_project_team_assignments"),
    ]

    operations = [
        migrations.CreateModel(
            name="GitLabCommitRecord",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("sha", models.CharField(max_length=40)),
                ("author_name", models.CharField(blank=True, max_length=255)),
                ("author_email_hash", models.CharField(blank=True, max_length=64)),
                ("authored_at", models.DateTimeField(blank=True, db_index=True, null=True)),
                ("committed_at", models.DateTimeField(blank=True, null=True)),
                ("additions", models.PositiveIntegerField(blank=True, null=True)),
                ("deletions", models.PositiveIntegerField(blank=True, null=True)),
                ("total_changes", models.PositiveIntegerField(blank=True, null=True)),
                ("web_url", models.URLField(blank=True, max_length=1024)),
                ("fetched_at", models.DateTimeField(auto_now=True)),
                ("gitlab_user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="contribution_commits", to="gitlab.gitlabuserrecord")),
                ("project", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="contribution_commits", to="gitlab.gitlabprojectmodel")),
            ],
            options={"ordering": ("-authored_at",)},
        ),
        migrations.AddConstraint(
            model_name="gitlabcommitrecord",
            constraint=models.UniqueConstraint(fields=("project", "sha"), name="uniq_gitlab_commit_per_project"),
        ),
        migrations.AddIndex(
            model_name="gitlabcommitrecord",
            index=models.Index(fields=["gitlab_user", "authored_at"], name="gl_commit_user_date_idx"),
        ),
        migrations.AddIndex(
            model_name="gitlabcommitrecord",
            index=models.Index(fields=["project", "authored_at"], name="gl_commit_project_date_idx"),
        ),
    ]
