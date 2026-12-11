import datetime

from django.db import migrations, models


def move_old_default_deadline(apps, schema_editor):
    HackathonCycle = apps.get_model("applications", "HackathonCycle")
    HackathonCycle.objects.filter(applications_close_on=datetime.date(2027, 1, 17)).update(
        applications_close_on=datetime.date(2027, 1, 10)
    )


class Migration(migrations.Migration):
    dependencies = [("applications", "0005_set_application_deadline")]

    operations = [
        migrations.AlterField(
            model_name="hackathoncycle",
            name="applications_close_on",
            field=models.DateField(
                blank=True,
                default=datetime.date(2027, 1, 10),
                help_text="Submission deadline confirmed as 10 January 2027. Update this date in admin if the schedule changes.",
                null=True,
            ),
        ),
        migrations.RunPython(move_old_default_deadline, migrations.RunPython.noop),
    ]
