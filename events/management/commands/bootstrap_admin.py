import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the initial Django administrator from Render environment variables."

    def handle(self, *args, **options):
        username = os.environ.get("ADMIN_USERNAME", "").strip()
        email = os.environ.get("ADMIN_EMAIL", "").strip()
        password = os.environ.get("ADMIN_PASSWORD", "")
        if not all((username, email, password)):
            self.stdout.write("No complete initial administrator credentials configured; skipping.")
            return

        User = get_user_model()
        existing = User.objects.filter(username=username).first()
        if existing:
            if existing.is_superuser and existing.is_staff:
                self.stdout.write("Initial administrator already exists; skipping.")
                return
            self.stdout.write(self.style.WARNING("ADMIN_USERNAME is already in use by a non-administrator; skipping bootstrap."))
            return

        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write("A Django administrator already exists; skipping bootstrap.")
            return

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS("Initial Django administrator created."))
