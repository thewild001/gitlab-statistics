import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
import uuid


class Migration(migrations.Migration):
    dependencies = [
        ("gitlab", "0008_gitlab_commit_records"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="GitLabAuthorIdentityMapping",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("email_fingerprint", models.CharField(db_index=True, max_length=64, unique=True)),
                ("is_active", models.BooleanField(default=True)),
                ("notes", models.CharField(blank=True, max_length=500)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("gitlab_user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="author_identity_mappings", to="gitlab.gitlabuserrecord")),
                ("verified_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="verified_gitlab_author_mappings", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ("gitlab_user__username",)},
        ),
    ]
