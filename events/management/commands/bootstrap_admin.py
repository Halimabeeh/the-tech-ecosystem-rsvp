import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create the initial Django administrator from Render environment variables."

    def handle(self, *args, **options):
        username = os.environ.get("ADMIN_USERNAME", "").strip()
        email = os.environ.get("ADMIN_EMAIL", "").strip()
        password = os.environ.get("ADMIN_PASSWORD", "")
        if not any((username, email, password)):
            self.stdout.write("No initial administrator credentials configured; skipping.")
            return
        if not all((username, email, password)):
            raise CommandError("Set ADMIN_USERNAME, ADMIN_EMAIL, and ADMIN_PASSWORD together.")

        User = get_user_model()
        existing = User.objects.filter(username=username).first()
        if existing:
            if existing.is_superuser and existing.is_staff:
                self.stdout.write("Initial administrator already exists; skipping.")
                return
            raise CommandError("ADMIN_USERNAME is already used by a non-administrator account.")

        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write("A Django administrator already exists; skipping bootstrap.")
            return

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS("Initial Django administrator created."))
