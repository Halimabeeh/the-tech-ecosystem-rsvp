import datetime

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("applications", "0004_project_build_context")]

    operations = [
        migrations.AlterField(
            model_name="hackathoncycle",
            name="applications_close_on",
            field=models.DateField(
                blank=True,
                default=datetime.date(2027, 1, 17),
                help_text="Proposed submission deadline: 17 January 2027. Update this date in admin if the schedule changes.",
                null=True,
            ),
        ),
        migrations.AlterField(
            model_name="hackathoncycle",
            name="deadline_note",
            field=models.CharField(
                default="Submit by 11:59 p.m. WAT on the displayed deadline.",
                max_length=240,
            ),
        ),
    ]
