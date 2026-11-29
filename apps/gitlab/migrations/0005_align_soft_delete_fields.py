# Align inherited soft-delete fields with the locked runtime package.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("gitlab", "0004_membership_scope_constraints")]

    operations = [
        migrations.RemoveField(model_name="gitlabprojectmodel", name="is_deleted"),
        migrations.RemoveField(model_name="productivitymodel", name="is_deleted"),
        migrations.AddField(model_name="gitlabprojectmodel", name="restored_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="gitlabprojectmodel", name="transaction_id", field=models.UUIDField(blank=True, null=True)),
        migrations.AddField(model_name="productivitymodel", name="restored_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="productivitymodel", name="transaction_id", field=models.UUIDField(blank=True, null=True)),
    ]
