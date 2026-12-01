from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("prospects", "0002_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="prospect",
            name="commercial_status",
            field=models.CharField(
                choices=[
                    ("new", "Nouveau"),
                    ("to_contact", "À contacter"),
                    ("contacted", "Contacté"),
                    ("qualifying", "En qualification"),
                    ("qualified", "Qualifié"),
                    ("numero_incorrect", "Numero Incorrect"),
                    ("rejected", "Non retenu"),
                    ("converted", "Converti"),
                ],
                default="new",
                max_length=20,
            ),
        ),
    ]
