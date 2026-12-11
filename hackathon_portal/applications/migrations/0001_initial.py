import uuid
import applications.models
from django.core.validators import FileExtensionValidator
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Challenge",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("slug", models.SlugField(unique=True)),
                ("focus_area", models.CharField(blank=True, max_length=120)),
                ("description", models.TextField()),
                ("context", models.TextField(blank=True)),
                ("is_active", models.BooleanField(default=True)),
                ("display_order", models.PositiveSmallIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["display_order", "title"]},
        ),
        migrations.CreateModel(
            name="TeamApplication",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("reference", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("team_name", models.CharField(max_length=120)),
                ("team_lead_email", models.EmailField(max_length=254)),
                ("team_lead_phone", models.CharField(blank=True, max_length=32)),
                ("project_title", models.CharField(max_length=180)),
                ("project_summary", models.TextField(max_length=1800)),
                ("problem_and_beneficiaries", models.TextField(max_length=1800)),
                ("technology_approach", models.TextField(max_length=2400)),
                ("proposal_pdf", models.FileField(blank=True, upload_to=applications.models.proposal_upload_path, validators=[FileExtensionValidator(["pdf"])])),
                ("status", models.CharField(choices=[("received", "Received"), ("under_review", "Under review"), ("accepted", "Accepted"), ("finalist", "Finalist"), ("not_selected", "Not selected"), ("withdrawn", "Withdrawn")], db_index=True, default="received", max_length=20)),
                ("reviewer_notes", models.TextField(blank=True)),
                ("score", models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True)),
                ("pitch_award", models.CharField(blank=True, choices=[("first", "1st main award"), ("second", "2nd main award"), ("third", "3rd main award"), ("finalist", "Finalist recognition")], max_length=16)),
                ("finalist_recognition", models.CharField(blank=True, help_text="Editable recognition for finalists outside the top three.", max_length=160)),
                ("submitted_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("challenge", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="applications", to="applications.challenge")),
            ],
            options={"ordering": ["-submitted_at"]},
        ),
        migrations.CreateModel(
            name="TeamMember",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("full_name", models.CharField(max_length=160)),
                ("date_of_birth", models.DateField()),
                ("occupation", models.CharField(max_length=120)),
                ("state", models.CharField(default="Adamawa", max_length=80)),
                ("local_government_area", models.CharField(max_length=100)),
                ("is_team_lead", models.BooleanField(default=False)),
                ("guardian_name", models.CharField(blank=True, max_length=160)),
                ("guardian_contact", models.CharField(blank=True, max_length=160)),
                ("guardian_consent", models.BooleanField(default=False)),
                ("application", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="members", to="applications.teamapplication")),
            ],
            options={"ordering": ["-is_team_lead", "id"]},
        ),
    ]
