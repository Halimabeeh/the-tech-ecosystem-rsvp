from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("applications", "0007_restore_january_17_deadline")]

    operations = [
        migrations.AddField(
            model_name="challenge",
            name="priority_areas",
            field=models.TextField(blank=True, help_text="One priority innovation area per line."),
        ),
        migrations.AddField(
            model_name="challenge",
            name="expected_outcomes",
            field=models.TextField(blank=True, help_text="One expected outcome per line."),
        ),
        migrations.AddField(
            model_name="challenge",
            name="potential_partners",
            field=models.TextField(blank=True, help_text="Potential partners identified in the portfolio; this does not mean they are confirmed partners."),
        ),
        migrations.AddField(
            model_name="challenge",
            name="design_considerations",
            field=models.TextField(blank=True),
        ),
    ]
