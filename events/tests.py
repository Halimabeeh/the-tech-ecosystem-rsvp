from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import EventContent, EventEdition


class EventRegistrationStateTests(TestCase):
    def create_event(self, slug, starts_at, **kwargs):
        return EventEdition.objects.create(
            title="The Tech Ecosystem",
            slug=slug,
            starts_at=starts_at,
            published=True,
            status=EventEdition.Status.PUBLISHED,
            **kwargs,
        )

    def test_registration_closes_when_event_starts(self):
        event = self.create_event(
            "past-event", timezone.now() - timedelta(hours=1)
        )

        self.assertFalse(event.is_registration_open)
        self.assertTrue(event.has_ended)

    def test_registration_remains_open_before_event_starts(self):
        event = self.create_event(
            "upcoming-event", timezone.now() + timedelta(days=1)
        )

        self.assertTrue(event.is_registration_open)
        self.assertFalse(event.has_ended)

    def test_registration_closes_when_an_event_is_underway(self):
        now = timezone.now()
        event = self.create_event(
            "ongoing-event",
            now - timedelta(hours=1),
            ends_at=now + timedelta(hours=1),
        )

        self.assertTrue(event.has_started)
        self.assertFalse(event.has_ended)
        self.assertFalse(event.is_registration_open)


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
)
class PublicEventViewTests(TestCase):
    def create_event(self, slug, starts_at, **kwargs):
        return EventEdition.objects.create(
            title="The Tech Ecosystem",
            slug=slug,
            starts_at=starts_at,
            published=True,
            status=EventEdition.Status.PUBLISHED,
            **kwargs,
        )

    def test_homepage_does_not_promote_a_past_event(self):
        self.create_event("past-event", timezone.now() - timedelta(days=1))

        response = self.client.get(reverse("home"))

        self.assertIsNone(response.context["event"])
        self.assertContains(response, "Next edition details are coming soon.")
        self.assertContains(response, 'href="https://www.mihubnigeria.com/"')
        self.assertContains(response, 'alt="Mentors Innovation Hub"')

    def test_homepage_promotes_registration_for_an_upcoming_event(self):
        event = self.create_event(
            "upcoming-event",
            timezone.now() + timedelta(days=1),
            venue_name="MIHub",
        )

        response = self.client.get(reverse("home"))

        self.assertContains(response, "Free · In person")
        self.assertContains(response, "MIHub")
        self.assertContains(
            response,
            reverse("register", args=[event.slug]),
        )

    def test_ended_event_links_to_the_next_published_edition(self):
        past = self.create_event(
            "past-event", timezone.now() - timedelta(days=1)
        )
        self.create_event("next-edition", timezone.now() + timedelta(days=7))

        response = self.client.get(reverse("event_detail", args=[past.slug]))

        self.assertContains(response, "This edition has ended.")
        self.assertContains(
            response,
            reverse("event_detail", args=["next-edition"]),
        )
        self.assertNotContains(
            response,
            reverse("register", args=[past.slug]),
        )

    def test_closed_event_registration_route_redirects_to_details(self):
        event = self.create_event(
            "past-event", timezone.now() - timedelta(days=1)
        )

        response = self.client.get(reverse("register", args=[event.slug]))

        self.assertRedirects(
            response,
            reverse("event_detail", args=[event.slug]),
        )

    def test_underway_event_explains_why_registration_is_closed(self):
        now = timezone.now()
        event = self.create_event(
            "ongoing-event",
            now - timedelta(hours=1),
            ends_at=now + timedelta(hours=1),
        )

        response = self.client.get(reverse("event_detail", args=[event.slug]))

        self.assertContains(
            response,
            "This edition is underway; registration is closed.",
        )

    def test_event_label_renders_as_text_not_template_syntax(self):
        event = self.create_event(
            "labelled-event",
            timezone.now() + timedelta(days=1),
            edition_label="Community Edition",
        )

        response = self.client.get(reverse("event_detail", args=[event.slug]))

        self.assertContains(response, "Community Edition")
        self.assertNotContains(response, "{{ event.edition_label")

    def test_demo_program_placeholders_render_when_details_are_missing(self):
        event = self.create_event(
            "placeholder-event", timezone.now() + timedelta(days=1)
        )

        response = self.client.get(reverse("event_detail", args=[event.slug]))

        self.assertContains(response, "Speaker announcements will appear here.")
        self.assertContains(response, "The event schedule will be published here.")
        self.assertContains(
            response,
            "Local projects and demos will be announced here.",
        )
        self.assertContains(
            response,
            "Stories from past editions will be shared here when available.",
        )

    def test_published_program_content_replaces_its_placeholder(self):
        event = self.create_event(
            "program-event", timezone.now() + timedelta(days=1)
        )
        EventContent.objects.create(
            event=event,
            kind=EventContent.Kind.SPEAKER,
            title="Amina Example",
            role="Community technologist",
            body="A confirmed speaker.",
        )
        EventContent.objects.create(
            event=event,
            kind=EventContent.Kind.SPEAKER,
            title="Bala Example",
            role="Product designer",
        )
        EventContent.objects.create(
            event=event,
            kind=EventContent.Kind.DEMO,
            title="Local project showcase",
            is_published=False,
        )

        response = self.client.get(reverse("event_detail", args=[event.slug]))

        self.assertContains(response, "Amina Example")
        self.assertContains(response, "Community technologist")
        self.assertContains(response, "Bala Example")
        self.assertEqual(response.content.count(b'class="speaker-card"'), 2)
        self.assertNotContains(response, "Speaker announcements will appear here.")
        self.assertNotContains(response, "Local project showcase")

    def test_program_content_can_be_filled_from_event_admin(self):
        event = self.create_event(
            "editable-event", timezone.now() + timedelta(days=1)
        )
        admin_user = get_user_model().objects.create_superuser(
            username="content-editor",
            email="editor@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.get(
            reverse("admin:events_eventedition_change", args=[event.pk])
        )

        self.assertEqual(response.status_code, 200)
        for section in (
            "Speakers",
            "Schedule",
            "Featured demos",
            "Attendee stories",
            "Event photos",
        ):
            with self.subTest(section=section):
                self.assertContains(response, section)
        self.assertContains(response, "Add another Speaker")
        self.assertContains(response, "Add another Featured demo")
        self.assertContains(response, "Image alt")
