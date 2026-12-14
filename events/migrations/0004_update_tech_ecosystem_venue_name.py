from django.db import migrations


def update_venue_name(apps, schema_editor):
    EventEdition = apps.get_model("events", "EventEdition")
    event = EventEdition.objects.filter(slug="tech-ecosystem-2026").first()
    if event and event.venue_name.strip().lower() in {"opp gt-bank", "opposite gt-bank"}:
        event.venue_name = "Mentors Innovation Hub Opp. GTBank"
        event.save(update_fields=["venue_name"])


def restore_venue_name(apps, schema_editor):
    EventEdition = apps.get_model("events", "EventEdition")
    EventEdition.objects.filter(
        slug="tech-ecosystem-2026",
        venue_name="Mentors Innovation Hub Opp. GTBank",
    ).update(venue_name="Opp GT-Bank")


class Migration(migrations.Migration):
    dependencies = [("events", "0003_eventcontent_image_file_alter_eventcontent_image_url")]

    operations = [
        migrations.RunPython(update_venue_name, restore_venue_name),
    ]
