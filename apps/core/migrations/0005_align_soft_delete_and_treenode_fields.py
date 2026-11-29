# Align inherited soft-delete and django-treenode fields with the locked runtime packages.
import django.core.validators
import django.db.models
from django.db import migrations, models
import uuid


class Migration(migrations.Migration):
    dependencies = [("core", "0004_alter_configparameter_options")]

    operations = [
        migrations.RemoveField(model_name="category", name="is_deleted"),
        migrations.RemoveField(model_name="configparameter", name="is_deleted"),
        migrations.RemoveField(model_name="municipality", name="is_deleted"),
        migrations.RemoveField(model_name="province", name="is_deleted"),
        migrations.AddField(model_name="category", name="restored_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="category", name="transaction_id", field=models.UUIDField(blank=True, null=True)),
        migrations.AddField(model_name="configparameter", name="restored_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="configparameter", name="transaction_id", field=models.UUIDField(blank=True, null=True)),
        migrations.AddField(model_name="municipality", name="restored_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="municipality", name="transaction_id", field=models.UUIDField(blank=True, null=True)),
        migrations.AddField(model_name="province", name="restored_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="province", name="transaction_id", field=models.UUIDField(blank=True, null=True)),
        migrations.AlterField(
            model_name="category",
            name="tn_priority",
            field=models.PositiveIntegerField(
                default=0,
                validators=[
                    django.core.validators.MinValueValidator(0),
                    django.core.validators.MaxValueValidator(9999999999),
                ],
                verbose_name="Priority",
            ),
        ),
    ]
