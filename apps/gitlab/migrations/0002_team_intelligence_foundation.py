# Generated for GitLab team intelligence foundation.
import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("gitlab", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Department",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=120, unique=True)),
                ("slug", models.SlugField(max_length=140, unique=True)),
                ("description", models.TextField(blank=True)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ("name",)},
        ),
        migrations.CreateModel(
            name="GitLabGroupRecord",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("external_id", models.PositiveBigIntegerField(db_index=True, unique=True)),
                ("name", models.CharField(max_length=255)),
                ("full_path", models.CharField(max_length=512, unique=True)),
                ("web_url", models.URLField(blank=True, max_length=1024)),
                ("last_synced_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("parent", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="children", to="gitlab.gitlabgrouprecord")),
            ],
            options={"ordering": ("full_path",)},
        ),
        migrations.CreateModel(
            name="GitLabSyncState",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("resource_type", models.CharField(max_length=64)),
                ("resource_key", models.CharField(max_length=255)),
                ("cursor", models.CharField(blank=True, max_length=255)),
                ("last_synced_at", models.DateTimeField(blank=True, null=True)),
                ("status", models.CharField(choices=[("pending", "Pending"), ("running", "Running"), ("success", "Success"), ("failed", "Failed")], default="pending", max_length=16)),
                ("last_error", models.TextField(blank=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name="GitLabUserRecord",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("external_id", models.PositiveBigIntegerField(db_index=True, unique=True)),
                ("username", models.CharField(db_index=True, max_length=255)),
                ("name", models.CharField(blank=True, max_length=255)),
                ("state", models.CharField(blank=True, max_length=32)),
                ("avatar_url", models.URLField(blank=True, max_length=1024)),
                ("web_url", models.URLField(blank=True, max_length=1024)),
                ("last_activity_on", models.DateField(blank=True, null=True)),
                ("last_synced_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ("username",)},
        ),
        migrations.CreateModel(
            name="Team",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=120)),
                ("slug", models.SlugField(max_length=140)),
                ("description", models.TextField(blank=True)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("department", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="teams", to="gitlab.department")),
                ("lead", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="led_gitlab_teams", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ("department__name", "name")},
        ),
        migrations.CreateModel(
            name="GitLabMembershipRecord",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("scope", models.CharField(choices=[("group", "Group"), ("project", "Project")], max_length=16)),
                ("gitlab_project_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("access_level", models.PositiveSmallIntegerField()),
                ("state", models.CharField(default="active", max_length=32)),
                ("expires_at", models.DateField(blank=True, null=True)),
                ("observed_at", models.DateTimeField(auto_now=True)),
                ("group", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="memberships", to="gitlab.gitlabgrouprecord")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="memberships", to="gitlab.gitlabuserrecord")),
            ],
        ),
        migrations.CreateModel(
            name="GitLabWebhookEvent",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("event_uuid", models.CharField(blank=True, max_length=128, null=True, unique=True)),
                ("event_type", models.CharField(db_index=True, max_length=100)),
                ("project_id", models.PositiveBigIntegerField(blank=True, db_index=True, null=True)),
                ("author_id", models.PositiveBigIntegerField(blank=True, db_index=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("payload", models.JSONField(default=dict)),
                ("received_at", models.DateTimeField(auto_now_add=True)),
                ("processed_at", models.DateTimeField(blank=True, null=True)),
                ("processing_error", models.TextField(blank=True)),
            ],
            options={"ordering": ("-received_at",)},
        ),
        migrations.CreateModel(
            name="TeamMember",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("role", models.CharField(blank=True, max_length=80)),
                ("is_active", models.BooleanField(default=True)),
                ("assigned_at", models.DateTimeField(auto_now_add=True)),
                ("gitlab_user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="team_assignments", to="gitlab.gitlabuserrecord")),
                ("local_user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="gitlab_team_assignments", to=settings.AUTH_USER_MODEL)),
                ("team", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="members", to="gitlab.team")),
            ],
        ),
        migrations.AddIndex(
            model_name="gitlabgrouprecord",
            index=models.Index(fields=["parent", "name"], name="gitlab_group_parent_name_idx"),
        ),
        migrations.AddConstraint(
            model_name="gitlabsyncstate",
            constraint=models.UniqueConstraint(fields=("resource_type", "resource_key"), name="uniq_gitlab_sync_resource"),
        ),
        migrations.AddConstraint(
            model_name="team",
            constraint=models.UniqueConstraint(fields=("department", "slug"), name="uniq_team_slug_per_department"),
        ),
        migrations.AddConstraint(
            model_name="gitlabmembershiprecord",
            constraint=models.UniqueConstraint(fields=("user", "group", "scope", "gitlab_project_id"), name="uniq_gitlab_membership_scope"),
        ),
        migrations.AddIndex(
            model_name="gitlabmembershiprecord",
            index=models.Index(fields=["scope", "access_level"], name="gitlab_member_scope_access_idx"),
        ),
        migrations.AddIndex(
            model_name="gitlabmembershiprecord",
            index=models.Index(fields=["gitlab_project_id"], name="gitlab_member_project_idx"),
        ),
        migrations.AddConstraint(
            model_name="teammember",
            constraint=models.UniqueConstraint(fields=("team", "gitlab_user"), name="uniq_gitlab_user_per_team"),
        ),
    ]
