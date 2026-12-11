import datetime
import applications.models
from django.core.validators import FileExtensionValidator
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("applications", "0001_initial")]
    operations = [
        migrations.CreateModel(
            name="HackathonCycle",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(default="MIHub 2026/2027 Multi-Sector Innovation Hackathon", max_length=160)),
                ("venue_name", models.CharField(default="MIHub", max_length=160)),
                ("venue_address", models.CharField(blank=True, max_length=240)),
                ("programme_starts", models.DateField(blank=True, help_text="Current portfolio programme dates begin 20 February 2027.", null=True)),
                ("programme_ends", models.DateField(blank=True, null=True)),
                ("applications_open_from", models.DateField(default=datetime.date(2026, 12, 16))),
                ("applications_close_on", models.DateField(blank=True, help_text="Leave blank until the exact February deadline is confirmed.", null=True)),
                ("deadline_note", models.CharField(default="Expected about one week before the hackathon; exact date to be confirmed.", max_length=240)),
                ("applications_enabled", models.BooleanField(default=False)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"verbose_name": "Hackathon cycle and application window", "verbose_name_plural": "Hackathon cycle and application window"},
        ),
        migrations.CreateModel(
            name="PrizePackage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("category", models.CharField(choices=[("first", "First main award"), ("second", "Second main award"), ("third", "Third main award"), ("finalist", "Finalist recognition (other seven teams)")], max_length=16, unique=True)),
                ("title", models.CharField(max_length=160)),
                ("details", models.TextField(blank=True, help_text="Describe cash/in-kind prizes, certificates, support or other recognition. This copy may be shown publicly.")),
                ("display_order", models.PositiveSmallIntegerField(default=0)),
                ("show_publicly", models.BooleanField(default=False)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["display_order"], "verbose_name": "Prize and finalist recognition", "verbose_name_plural": "Prizes and finalist recognition"},
        ),
        migrations.AlterField(
            model_name="teamapplication", name="proposal_pdf",
            field=models.FileField(upload_to=applications.models.proposal_upload_path, validators=[FileExtensionValidator(["pdf"])]),
        ),
    ]
