from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):
    dependencies = [
        ("gitlab", "0003_expand_gitlab_project_identifier"),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name="gitlabmembershiprecord",
            name="uniq_gitlab_membership_scope",
        ),
        migrations.AddConstraint(
            model_name="gitlabmembershiprecord",
            constraint=models.UniqueConstraint(
                fields=("user", "group"),
                condition=Q(scope="group"),
                name="uniq_gitlab_group_membership",
            ),
        ),
        migrations.AddConstraint(
            model_name="gitlabmembershiprecord",
            constraint=models.UniqueConstraint(
                fields=("user", "gitlab_project_id"),
                condition=Q(scope="project"),
                name="uniq_gitlab_project_membership",
            ),
        ),
        migrations.AddConstraint(
            model_name="gitlabmembershiprecord",
            constraint=models.CheckConstraint(
                condition=(
                    Q(scope="group", group__isnull=False, gitlab_project_id__isnull=True)
                    | Q(scope="project", group__isnull=False, gitlab_project_id__isnull=False)
                ),
                name="valid_gitlab_membership_scope",
            ),
        ),
    ]
