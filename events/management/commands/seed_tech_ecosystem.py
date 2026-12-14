from datetime import datetime
from zoneinfo import ZoneInfo
from django.core.management.base import BaseCommand
from events.models import EventEdition

class Command(BaseCommand):
    help = "Create a draft Tech Ecosystem event edition for organizers to configure."
    def add_arguments(self, parser):
        parser.add_argument("--publish", action="store_true", help="Publish the prefilled 2026 event so public registration opens.")
    def handle(self, *args, **options):
        is_published = options["publish"]
        event, created = EventEdition.objects.get_or_create(slug="tech-ecosystem-2026", defaults={
            "title":"The Tech Ecosystem", "edition_label":"MIHub Anniversary Edition · 2026",
            "summary":"A room full of ideas, people building things, and opportunities worth showing up for.",
            "starts_at":datetime(2026, 12, 16, 9, 0, tzinfo=ZoneInfo("Africa/Lagos")),
            "description":"Meet tech leaders and innovators, explore live demos and local projects, take part in career and networking activities, and get a first look at the upcoming MIHub hackathon.",
            "venue_name":"Mentors Innovation Hub Opp. GTBank", "venue_address":"Galadima Aminu Road, Jimeta, Yola, Adamawa State, Nigeria",
            "map_url":"https://maps.google.com/?q=9.269562,12.440816", "status":EventEdition.Status.PUBLISHED if is_published else EventEdition.Status.DRAFT, "published":is_published,
        })
        if not created and is_published:
            event.published = True
            event.status = EventEdition.Status.PUBLISHED
            event.save(update_fields=["published", "status"])
        state = "published" if event.published else "draft"
        self.stdout.write(self.style.SUCCESS(("Created " if created else "Found existing ") + state + " event " + str(event) + "."))
