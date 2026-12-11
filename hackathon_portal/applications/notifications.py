import logging

from django.conf import settings
from django.core.mail import send_mail

from .models import PrizePackage, TeamApplication

logger = logging.getLogger(__name__)

STATUS_EMAILS = {
    TeamApplication.Status.RECEIVED: (
        "Application received",
        "We have received your team's application. This confirms receipt only; your team has not yet been accepted into the hackathon.",
    ),
    TeamApplication.Status.UNDER_REVIEW: (
        "Application under review",
        "Your team's application is now under review. No action is needed unless the organizers contact you.",
    ),
    TeamApplication.Status.ACCEPTED: (
        "Your team has been accepted",
        "Your team has been accepted for the next stage of the hackathon. This is not yet a finalist selection; the ten finalists will be notified separately.",
    ),
    TeamApplication.Status.FINALIST: (
        "Your team is a finalist",
        "Your team is among the ten finalists invited to pitch at The Hackathon. Every finalist team receives recognition, and the top three receive the main awards.",
    ),
    TeamApplication.Status.NOT_SELECTED: (
        "Application update",
        "Your team was not selected to move forward in this round. Thank you for the time and thought you put into your application and for contributing to the MIHub hackathon community.",
    ),
    TeamApplication.Status.WITHDRAWN: (
        "Application withdrawn",
        "Your team's application has been marked as withdrawn. If this was a mistake, please contact MIHub through its website.",
    ),
}


def send_application_status_email(application):
    """Send a status notice to the team lead; return False on delivery failure."""
    subject_label, summary = STATUS_EMAILS[application.status]
    if application.status == TeamApplication.Status.FINALIST:
        if application.pitch_award in {
            TeamApplication.PitchAward.FIRST,
            TeamApplication.PitchAward.SECOND,
            TeamApplication.PitchAward.THIRD,
        }:
            subject_label = f"Final pitch result: {application.get_pitch_award_display()}"
            summary = f"Your team received the {application.get_pitch_award_display().lower()} at The Hackathon final pitch."
        elif application.finalist_recognition:
            summary = f"Your team is among the ten finalists invited to pitch. MIHub's recognition for your team is: {application.finalist_recognition}. The top three receive the main awards."
        prize_package = PrizePackage.objects.filter(category=application.pitch_award).first()
        if prize_package and prize_package.details:
            summary += f"\n\n{prize_package.title}:\n{prize_package.details}"
    reference = str(application.reference).upper()
    status_url = f"{settings.SITE_URL.rstrip('/')}/status/"
    body = (
        f"Hello {application.team_name},\n\n{summary}\n\n"
        f"Current status: {application.get_status_display()}\n"
        f"Application reference: {reference}\n"
        f"Check your status: {status_url}\n\n"
        "The Hackathon · MIHub 5th Anniversary Series"
    )
    try:
        sent = send_mail(
            f"Hackathon application update: {subject_label}",
            body,
            settings.DEFAULT_FROM_EMAIL,
            [application.team_lead_email],
            fail_silently=False,
        )
    except Exception:
        logger.exception("Hackathon status email failed for application %s", application.reference.hex[:12])
        return False
    if sent != 1:
        logger.error("Hackathon status email was not accepted for application %s", application.reference.hex[:12])
        return False
    return True
