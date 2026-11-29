from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("gitlab", "0002_team_intelligence_foundation"),
    ]

    operations = [
        migrations.AlterField(
            model_name="gitlabprojectmodel",
            name="gitlab_project_id",
            field=models.CharField(max_length=20),
        ),
    ]
