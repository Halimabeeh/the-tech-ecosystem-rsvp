import datetime

from django.db import migrations, models


def restore_confirmed_deadline(apps, schema_editor):
    HackathonCycle = apps.get_model("applications", "HackathonCycle")
    HackathonCycle.objects.filter(applications_close_on=datetime.date(2027, 1, 10)).update(
        applications_close_on=datetime.date(2027, 1, 17)
    )


class Migration(migrations.Migration):
    dependencies = [("applications", "0006_confirm_january_10_deadline")]

    operations = [
        migrations.AlterField(
            model_name="hackathoncycle",
            name="applications_close_on",
            field=models.DateField(
                blank=True,
                default=datetime.date(2027, 1, 17),
                help_text="Submission deadline: 17 January 2027, 11:59 p.m. WAT. Update this date in admin if the schedule changes.",
                null=True,
            ),
        ),
        migrations.RunPython(restore_confirmed_deadline, migrations.RunPython.noop),
    ]
