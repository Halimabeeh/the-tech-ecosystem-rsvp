from datetime import date, timedelta
from io import StringIO
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from .forms import TeamMemberForm
from .models import Challenge, HackathonCycle, TeamApplication, TeamMember
from .notifications import send_application_status_email


class TeamMemberEligibilityTests(TestCase):
    def member_data(self, dob, **overrides):
        data = {
            "full_name": "Amina Yusuf",
            "date_of_birth": dob.isoformat(),
            "occupation": "Student",
            "state": "Adamawa",
            "local_government_area": "Yola North",
            "guardian_name": "",
            "guardian_contact": "",
            "guardian_consent": "",
        }
        data.update(overrides)
        return data

    def test_age_16_and_age_30_are_allowed(self):
        today = timezone.localdate()
        for years in (16, 30):
            with self.subTest(age=years):
                dob = date(today.year - years, today.month, today.day) - timedelta(days=1)
                guardian = (
                    {"guardian_name": "Parent Yusuf", "guardian_contact": "08000000000", "guardian_consent": "on"}
                    if years < 18 else {}
                )
                form = TeamMemberForm(self.member_data(dob, **guardian))
                self.assertTrue(form.is_valid(), form.errors)

    def test_under_16_and_over_30_are_rejected(self):
        today = timezone.localdate()
        for years in (15, 31):
            with self.subTest(age=years):
                dob = date(today.year - years, today.month, today.day) - timedelta(days=1)
                form = TeamMemberForm(self.member_data(dob))
                self.assertFalse(form.is_valid())
                self.assertIn("date_of_birth", form.errors)

    def test_under_18_requires_guardian_consent(self):
        today = timezone.localdate()
        dob = date(today.year - 17, today.month, today.day) - timedelta(days=1)
        form = TeamMemberForm(self.member_data(dob))
        self.assertFalse(form.is_valid())
        self.assertIn("__all__", form.errors)


@override_settings(
    DEBUG=True,
    LOCAL_PREVIEW_MODE=True,
    PROPOSAL_STORAGE_CONFIGURED=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    SITE_URL="https://hackathon.example.test",
)
class ApplicationFlowTests(TestCase):
    def setUp(self):
        self.challenge = Challenge.objects.create(
            title="Community Health",
            slug="community-health",
            focus_area="Health",
            description="Improve access to trusted community health information.",
        )
        HackathonCycle.objects.create(pk=1, programme_ends=date(2027, 3, 15))
        self.temp_media = TemporaryDirectory()
        self.override = override_settings(MEDIA_ROOT=self.temp_media.name)
        self.override.enable()

    def tearDown(self):
        self.override.disable()
        self.temp_media.cleanup()

    def application_data(self):
        today = timezone.localdate()
        dob = date(today.year - 22, today.month, today.day) - timedelta(days=1)
        return {
            "team_name": "Village Health Builders",
            "team_lead_email": "lead@example.com",
            "team_lead_phone": "08000000000",
            "challenge": str(self.challenge.pk),
            "project_title": "Health Connect",
            "project_summary": "A lightweight way to reach community health workers.",
            "problem_and_beneficiaries": "Rural families need timely guidance.",
            "technology_approach": "An offline-first service with local referral points.",
            "technology_stack": "Android app, SMS gateway, and a Django API.",
            "data_sources": "Public health guidance with permission from local providers.",
            "community_reach": "Community health workers and SMS in local languages.",
            "privacy_acknowledged": "on",
            "members-TOTAL_FORMS": "1",
            "members-INITIAL_FORMS": "0",
            "members-MIN_NUM_FORMS": "1",
            "members-MAX_NUM_FORMS": "4",
            "members-0-full_name": "Amina Yusuf",
            "members-0-date_of_birth": dob.isoformat(),
            "members-0-occupation": "Student",
            "members-0-state": "Adamawa",
            "members-0-local_government_area": "Yola North",
            "members-0-guardian_name": "",
            "members-0-guardian_contact": "",
        }

    def test_successful_application_is_saved_and_receipt_email_sent(self):
        data = self.application_data()
        data["proposal_pdf"] = SimpleUploadedFile(
            "proposal.pdf", b"%PDF-1.4\nHackathon proposal", content_type="application/pdf"
        )
        response = self.client.post("/", data=data)

        self.assertEqual(response.status_code, 302)
        application = TeamApplication.objects.get()
        member = TeamMember.objects.get(application=application)
        self.assertEqual(application.status, TeamApplication.Status.RECEIVED)
        self.assertTrue(member.is_team_lead)
        self.assertIn(str(application.reference), response["Location"])
        self.assertTrue(application.proposal_pdf.name.endswith(".pdf"))
        self.assertEqual(len(mail.outbox), 1)
        receipt = self.client.get(response["Location"])
        self.assertContains(receipt, "This confirms your application was received")
        self.assertContains(receipt, str(application.reference).upper())

    def test_application_form_rejects_missing_proposal(self):
        response = self.client.post("/", data=self.application_data())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(TeamApplication.objects.count(), 0)
        self.assertContains(response, "This field is required")

    def test_status_email_includes_reference_and_status_link(self):
        application = TeamApplication.objects.create(
            team_name="Village Health Builders",
            team_lead_email="lead@example.com",
            challenge=self.challenge,
            project_title="Health Connect",
            project_summary="A lightweight health tool.",
            problem_and_beneficiaries="Rural families need guidance.",
            technology_approach="An offline-first tool.",
            technology_stack="Django and Android.",
            data_sources="Public health information.",
            community_reach="SMS and local partners.",
            proposal_pdf=SimpleUploadedFile("proposal.pdf", b"%PDF-1.4"),
        )

        self.assertTrue(send_application_status_email(application))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(str(application.reference).upper(), mail.outbox[0].body)
        self.assertIn("https://hackathon.example.test/status/", mail.outbox[0].body)
        self.assertIn("not yet been accepted", mail.outbox[0].body)

    def test_proposal_download_is_staff_only(self):
        application = TeamApplication.objects.create(
            team_name="Village Health Builders",
            team_lead_email="lead@example.com",
            challenge=self.challenge,
            project_title="Health Connect",
            project_summary="A lightweight health tool.",
            problem_and_beneficiaries="Rural families need guidance.",
            technology_approach="An offline-first tool.",
            technology_stack="Django and Android.",
            data_sources="Public health information.",
            community_reach="SMS and local partners.",
            proposal_pdf=SimpleUploadedFile("proposal.pdf", b"%PDF-1.4 private proposal"),
        )
        url = f"/organizer/proposals/{application.pk}/"

        self.assertEqual(self.client.get(url).status_code, 403)
        staff = __import__("django.contrib.auth", fromlist=["get_user_model"]).get_user_model().objects.create_user(
            username="reviewer", password="a-long-test-password", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertIn("attachment; filename=\"proposal-", response["Content-Disposition"])
        self.assertEqual(response.content, b"%PDF-1.4 private proposal")

    def test_retention_cleanup_dry_run_never_deletes_data(self):
        application = self._create_application_with_member_and_proposal()
        proposal_path = application.proposal_pdf.path
        output = StringIO()

        with patch("applications.management.commands.purge_expired_applications.timezone.localdate", return_value=date(2027, 9, 15)):
            call_command("purge_expired_applications", stdout=output)

        application.refresh_from_db()
        self.assertIn("Dry run: 1 application(s)", output.getvalue())
        self.assertEqual(TeamMember.objects.filter(application=application).count(), 1)
        self.assertTrue(os.path.exists(proposal_path))

    def test_retention_cleanup_executes_after_six_months(self):
        application = self._create_application_with_member_and_proposal()
        proposal_path = application.proposal_pdf.path
        output = StringIO()

        with patch("applications.management.commands.purge_expired_applications.timezone.localdate", return_value=date(2027, 9, 15)):
            call_command("purge_expired_applications", "--execute", stdout=output)

        self.assertIn("Deleted 1 expired application(s)", output.getvalue())
        self.assertFalse(TeamApplication.objects.filter(pk=application.pk).exists())
        self.assertEqual(TeamMember.objects.count(), 0)
        self.assertFalse(os.path.exists(proposal_path))

    def test_retention_cleanup_waits_until_six_months_after_programme(self):
        self._create_application_with_member_and_proposal()
        output = StringIO()

        with patch("applications.management.commands.purge_expired_applications.timezone.localdate", return_value=date(2027, 9, 14)):
            call_command("purge_expired_applications", "--execute", stdout=output)

        self.assertIn("No applications are eligible yet", output.getvalue())
        self.assertEqual(TeamApplication.objects.count(), 1)

    def _create_application_with_member_and_proposal(self):
        application = TeamApplication.objects.create(
            team_name="Village Health Builders",
            team_lead_email="lead@example.com",
            challenge=self.challenge,
            project_title="Health Connect",
            project_summary="A lightweight health tool.",
            problem_and_beneficiaries="Rural families need guidance.",
            technology_approach="An offline-first tool.",
            technology_stack="Django and Android.",
            data_sources="Public health information.",
            community_reach="SMS and local partners.",
            proposal_pdf=SimpleUploadedFile("proposal.pdf", b"%PDF-1.4 private proposal"),
        )
        TeamMember.objects.create(
            application=application,
            full_name="Amina Yusuf",
            date_of_birth=date(2004, 1, 1),
            occupation="Student",
            local_government_area="Yola North",
            is_team_lead=True,
        )
        return application

