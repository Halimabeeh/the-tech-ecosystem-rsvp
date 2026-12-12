import calendar
import logging

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from applications.models import HackathonCycle, TeamApplication

logger = logging.getLogger(__name__)


RETENTION_MONTHS = 6


def add_months(value, months):
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return value.replace(year=year, month=month, day=day)


class Command(BaseCommand):
    help = (
        "Report applications eligible for deletion six months after the programme ends. "
        "Pass --execute to permanently delete application records and proposal PDFs."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--execute",
            action="store_true",
            help="Permanently delete eligible application records and their proposal PDFs.",
        )

    def handle(self, *args, **options):
        cycle = HackathonCycle.objects.filter(pk=1).first()
        if not cycle or not cycle.programme_ends:
            raise CommandError(
                "Set the programme end date in the Hackathon cycle settings before running retention cleanup."
            )

        purge_after = add_months(cycle.programme_ends, RETENTION_MONTHS)
        today = timezone.localdate()
        if today < purge_after:
            self.stdout.write(
                f"No applications are eligible yet. The six-month retention period ends on {purge_after:%-d %B %Y}."
            )
            return

        applications = TeamApplication.objects.prefetch_related("members").order_by("pk")
        count = applications.count()
        if not options["execute"]:
            self.stdout.write(
                self.style.WARNING(
                    f"Dry run: {count} application(s) are eligible for deletion. "
                    "No records or files were changed. Run again with --execute to delete them."
                )
            )
            return

        deleted = 0
        failures = 0
        for application in applications.iterator():
            try:
                if application.proposal_pdf:
                    application.proposal_pdf.delete(save=False)
                application.delete()
                deleted += 1
            except Exception:
                # Report failures without printing personal application details; a
                # later run can retry any records that remain.
                failures += 1
                logger.exception("Retention cleanup could not remove an expired application")
                self.stderr.write("Could not remove one application and its proposal file; review server logs.")

        self.stdout.write(self.style.SUCCESS(f"Deleted {deleted} expired application(s) and their member records."))
        if failures:
            raise CommandError(f"{failures} application(s) could not be deleted; review server logs and retry.")
