from django.core.management.base import BaseCommand
from datetime import date
from applications.models import Challenge, HackathonCycle, PrizePackage

CHALLENGES = [
    ("climate-resilience", "Climate Resilience, Disaster Preparedness and Early Warning", "Climate and disaster resilience", "Accessible, affordable, community-driven technologies that help vulnerable communities anticipate climate risks, receive timely warnings and coordinate preventive action."),
    ("climate-smart-agriculture", "Climate-Smart Agriculture, Food Security and Sustainable Food Systems", "Agriculture and food systems", "Technology that helps smallholder farmers improve productivity, adapt to changing climate, reduce post-harvest losses and access sustainable markets."),
    ("humanitarian-recovery", "Displacement, Humanitarian Coordination and Community Recovery", "Humanitarian response", "Secure, accessible and responsible digital solutions that improve humanitarian coordination and help displaced and returning households access services and recovery opportunities."),
    ("water-wash", "Water Security, Sanitation and Climate-Resilient WASH", "Water, sanitation and hygiene", "Affordable technologies for monitoring water availability and quality, improving water access and maintaining community water infrastructure."),
    ("youth-employability", "Youth Employability, Digital Skills and Economic Reintegration", "Youth livelihoods", "Technology that improves access to market-relevant skills, vocational training, employment, entrepreneurship and remote-work pathways."),
    ("community-health", "Community Health, Nutrition and Disease Prevention", "Health and nutrition", "Technology-enabled solutions that improve access to community health information, nutrition services, frontline-worker support and early risk reporting."),
    ("education-access", "Education Access, Learning Recovery and Child Protection", "Education", "Affordable and accessible solutions that help underserved and displaced learners access education, recover learning and remain connected to safe opportunities."),
    ("financial-inclusion", "Financial Inclusion, MSME Recovery and Digital Enterprise Development", "Enterprise and finance", "Digital tools that improve access to financial services, business management, markets and growth opportunities for small businesses and underserved entrepreneurs."),
    ("environment-waste", "Environmental Sustainability, Waste Management and Green Innovation", "Environment and green economy", "Practical innovations that reduce pollution, improve waste management, promote recycling and create economic opportunities through sustainable resource use."),
    ("digital-governance", "Digital Governance, Community Data and Public-Service Innovation", "Governance and public services", "Digital technologies that help institutions identify community needs, coordinate interventions, monitor projects and improve essential public services."),
]

class Command(BaseCommand):
    help = "Load or update the ten draft challenges from MIHub's Innovation Challenge Portfolio."
    def handle(self, *args, **options):
        for position, (slug, title, focus, description) in enumerate(CHALLENGES, start=1):
            Challenge.objects.get_or_create(slug=slug, defaults={"title": title, "focus_area": focus, "description": description, "display_order": position})
        HackathonCycle.objects.get_or_create(pk=1, defaults={
            "name": "The Hackathon · MIHub 5th Anniversary Series",
            "venue_name": "MIHub, Yola, Adamawa State, Nigeria",
            "programme_starts": date(2027, 2, 20),
            "programme_ends": date(2027, 3, 15),
            "applications_open_from": date(2026, 12, 16),
            "applications_close_on": date(2027, 1, 17),
            "deadline_note": "Submit by 11:59 p.m. WAT on the displayed deadline.",
            "applications_enabled": False,
        })
        cycle = HackathonCycle.objects.get(pk=1)
        changed_fields = []
        if cycle.applications_close_on is None or cycle.applications_close_on == date(2027, 1, 10):
            cycle.applications_close_on = date(2027, 1, 17)
            changed_fields.append("applications_close_on")
        if cycle.deadline_note == "Expected about one week before the hackathon; exact February date to be confirmed.":
            cycle.deadline_note = "Submit by 11:59 p.m. WAT on the displayed deadline."
            changed_fields.append("deadline_note")
        if changed_fields:
            cycle.save(update_fields=changed_fields + ["updated_at"])
        prize_defaults = [
            (PrizePackage.Category.FIRST, "First Main Award", 1),
            (PrizePackage.Category.SECOND, "Second Main Award", 2),
            (PrizePackage.Category.THIRD, "Third Main Award", 3),
            (PrizePackage.Category.FINALIST, "Finalist Recognition", 4),
        ]
        for category, title, display_order in prize_defaults:
            PrizePackage.objects.get_or_create(category=category, defaults={"title": title, "display_order": display_order})
        self.stdout.write(self.style.SUCCESS("Loaded 10 challenge areas, the draft application window and four editable prize packages. Review them in Django admin before opening applications."))
