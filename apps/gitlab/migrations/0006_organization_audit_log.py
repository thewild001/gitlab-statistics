import django.conf
import django.db.models.deletion
from django.db import migrations, models
import uuid


class Migration(migrations.Migration):
    dependencies = [
        ("gitlab", "0005_align_soft_delete_fields"),
        migrations.swappable_dependency(django.conf.settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="OrganizationAuditLog",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("action", models.CharField(choices=[("create", "Create"), ("update", "Update"), ("deactivate", "Deactivate"), ("assign", "Assign"), ("remove", "Remove")], max_length=16)),
                ("entity_type", models.CharField(max_length=32)),
                ("entity_id", models.UUIDField()),
                ("entity_label", models.CharField(max_length=255)),
                ("changes", models.JSONField(blank=True, default=dict)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="gitlab_organization_actions", to=django.conf.settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ("-created_at",)},
        ),
        migrations.AddIndex(
            model_name="organizationauditlog",
            index=models.Index(fields=["entity_type", "entity_id"], name="org_audit_entity_idx"),
        ),
        migrations.AddIndex(
            model_name="organizationauditlog",
            index=models.Index(fields=["actor", "created_at"], name="org_audit_actor_time_idx"),
        ),
    ]
