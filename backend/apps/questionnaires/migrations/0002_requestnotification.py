import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("questionnaires", "0001_initial")]
    operations = [migrations.CreateModel(
        name="RequestNotification",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
            ("next_attempt_at", models.DateTimeField(default=django.utils.timezone.now, db_index=True)),
            ("attempts", models.PositiveIntegerField(default=0)),
            ("sent_at", models.DateTimeField(null=True, blank=True)),
            ("last_error", models.CharField(max_length=80, blank=True)),
            ("session", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="notification", to="questionnaires.questionnairesession")),
        ],
    )]
