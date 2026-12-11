from django.db import migrations, models


PORTFOLIO_CHALLENGE_SLUGS = [
    "climate-resilience",
    "climate-smart-agriculture",
    "humanitarian-recovery",
    "water-wash",
    "youth-employability",
    "community-health",
    "education-access",
    "financial-inclusion",
    "environment-waste",
    "digital-governance",
]


def activate_portfolio_challenges(apps, schema_editor):
    Challenge = apps.get_model("applications", "Challenge")
    Challenge.objects.filter(slug__in=PORTFOLIO_CHALLENGE_SLUGS).update(is_active=True)


class Migration(migrations.Migration):
    dependencies = [("applications", "0003_alter_hackathoncycle_name")]

    operations = [
        migrations.AddField(
            model_name="teamapplication",
            name="technology_stack",
            field=models.TextField(default="", max_length=1200),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="teamapplication",
            name="data_sources",
            field=models.TextField(default="", max_length=1200),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="teamapplication",
            name="community_reach",
            field=models.TextField(default="", max_length=1800),
            preserve_default=False,
        ),
        migrations.RunPython(activate_portfolio_challenges, migrations.RunPython.noop),
    ]
