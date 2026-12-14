import logging
from mimetypes import guess_type

from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db import IntegrityError, transaction
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.cache import patch_cache_control
from django.core.files.storage import default_storage
from django.core.mail import send_mail
from django.conf import settings
from .forms import EventContentForm, RegistrationForm
from .models import EventContent, EventEdition, Registration

logger = logging.getLogger(__name__)


def next_published_event(exclude_pk=None):
    events = EventEdition.objects.filter(
        published=True, status=EventEdition.Status.PUBLISHED
    ).order_by("starts_at", "created_at")
    if exclude_pk is not None:
        events = events.exclude(pk=exclude_pk)
    now = timezone.now()
    return events.filter(starts_at__gt=now).first() or events.filter(
        starts_at__isnull=True
    ).first()


def home(request):
    event = next_published_event()
    return render(request, "events/home.html", {"event": event})


def register(request, slug):
    event = get_object_or_404(EventEdition, slug=slug, published=True, status=EventEdition.Status.PUBLISHED)
    if not event.is_registration_open:
        messages.info(request, "Registration for this edition is currently closed.")
        return redirect("event_detail", slug=slug)
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    locked = EventEdition.objects.select_for_update().get(pk=event.pk)
                    if not locked.is_registration_open:
                        messages.error(request, "Registration is currently closed or full.")
                        return redirect("event_detail", slug=slug)
                    registration = form.save(commit=False)
                    registration.event = locked
                    registration.status = Registration.Status.CONFIRMED if locked.available_spots is None or locked.available_spots > 0 else Registration.Status.WAITLISTED
                    registration.save()
            except IntegrityError:
                form.add_error("email", "This email address is already registered for this event.")
            else:
                send_confirmation(registration)
                send_registration_count_update(registration)
                return redirect("registration_complete", slug=slug, code=registration.checkin_code)
    else:
        form = RegistrationForm()
    return render(request, "events/register.html", {"event":event,"form":form})


def send_confirmation(registration):
    event = registration.event
    date_text = timezone.localtime(event.starts_at).strftime("%A, %d %B %Y at %I:%M %p") if event.starts_at else "Date and time will be shared soon"
    venue = event.venue_name or "Venue details will be shared soon"
    address = event.venue_address or "The full address will be sent in an event update."
    status_line = "Your place is confirmed." if registration.status == Registration.Status.CONFIRMED else "You are on the waitlist. We will email you if a place opens."
    map_line = f"\nMap: {event.map_url}" if event.map_url else ""
    event_link = f"{settings.SITE_URL}/events/{event.slug}/"
    body = f"Hi {registration.name},\n\n{status_line}\n\n{event.title}\n{date_text}\n{venue}\n{address}{map_line}\nEvent details: {event_link}\nMore about MIHub: https://www.mihubnigeria.com/\n\nLook forward to inspiring talks, hands-on demos, local tech showcases, networking and a preview of the upcoming MIHub hackathon.\n\nYour check-in code: {registration.checkin_code}\n\nWe look forward to seeing you.\nThe Tech Ecosystem team\nBrought to you by Mentors Innovation Hub (MIHub)"
    sent = send_mail(f"{event.title} registration", body, settings.DEFAULT_FROM_EMAIL, [registration.email], fail_silently=True)
    if sent:
        Registration.objects.filter(pk=registration.pk).update(confirmation_sent_at=timezone.now())


def send_registration_count_update(registration):
    """Send the organizer an aggregate count update, without attendee details."""
    event = registration.event
    confirmed = event.registrations.filter(status=Registration.Status.CONFIRMED).count()
    waitlisted = event.registrations.filter(status=Registration.Status.WAITLISTED).count()
    body = (
        f"A new RSVP was recorded for {event.title}.\n\n"
        f"Confirmed: {confirmed}\nWaitlisted: {waitlisted}\n\n"
        f"View the private organizer dashboard: {settings.SITE_URL}/organizer/\n"
    )
    send_mail(
        f"RSVP update: {event.title} ({confirmed} confirmed)",
        body,
        settings.DEFAULT_FROM_EMAIL,
        [settings.ORGANIZER_EMAIL],
        fail_silently=True,
    )


@user_passes_test(lambda user: user.is_active and user.is_staff, login_url="admin:login")
def organizer_dashboard(request):
    events = EventEdition.objects.order_by("-starts_at")
    summaries = []
    for event in events:
        regs = event.registrations.all()
        summaries.append({
            "event": event,
            "confirmed": regs.filter(status=Registration.Status.CONFIRMED).count(),
            "waitlisted": regs.filter(status=Registration.Status.WAITLISTED).count(),
            "cancelled": regs.filter(status=Registration.Status.CANCELLED).count(),
            "recent": regs[:10],
        })
    return render(request, "events/organizer.html", {"summaries": summaries})


CONTENT_KINDS = {
    "speaker": EventContent.Kind.SPEAKER,
    "schedule": EventContent.Kind.AGENDA,
    "demo": EventContent.Kind.DEMO,
    "story": EventContent.Kind.TESTIMONIAL,
    "photo": EventContent.Kind.PHOTO,
}


@user_passes_test(lambda user: user.is_active and user.is_staff, login_url="admin:login")
def organizer_event_content(request, event_id):
    event = get_object_or_404(EventEdition, pk=event_id)
    groups = [
        ("speaker", "Speakers", EventContent.Kind.SPEAKER, "Add a speaker"),
        ("schedule", "Schedule", EventContent.Kind.AGENDA, "Add a schedule item"),
        ("demo", "Featured demos", EventContent.Kind.DEMO, "Add a demo"),
        ("story", "Attendee stories", EventContent.Kind.TESTIMONIAL, "Add a story"),
        ("photo", "Event photos", EventContent.Kind.PHOTO, "Add a photo"),
    ]
    return render(request, "events/organizer_content.html", {
        "event": event,
        "groups": [
            {"slug": slug, "title": title, "kind": kind,
             "add_label": add_label,
             "items": event.content_items.filter(kind=kind).order_by("sort_order", "starts_at", "id")}
            for slug, title, kind, add_label in groups
        ],
    })


@user_passes_test(lambda user: user.is_active and user.is_staff, login_url="admin:login")
def organizer_content_add(request, event_id, kind):
    event = get_object_or_404(EventEdition, pk=event_id)
    kind_value = CONTENT_KINDS.get(kind)
    if not kind_value:
        return redirect("organizer_event_content", event_id=event.pk)
    form = EventContentForm(
        request.POST or None,
        request.FILES or None,
        initial={"kind": kind_value, "is_published": True},
    )
    if kind_value == EventContent.Kind.PHOTO:
        form.fields["image_alt"].required = True
    if kind_value in (EventContent.Kind.SPEAKER, EventContent.Kind.AGENDA, EventContent.Kind.DEMO):
        form.fields["title"].required = True
    if kind_value == EventContent.Kind.TESTIMONIAL:
        form.fields["body"].required = True
    valid = form.is_valid() if request.method == "POST" else False
    if valid:
        item = form.save(commit=False)
        item.event = event
        item.kind = kind_value
        item.save()
        messages.success(request, "Content added to this event.")
        return redirect("organizer_event_content", event_id=event.pk)
    return render(request, "events/organizer_content_form.html", {
        "event": event, "form": form, "page_title": f"{dict(EventContent.Kind.choices)[kind_value]} details",
    })


@user_passes_test(lambda user: user.is_active and user.is_staff, login_url="admin:login")
def organizer_content_edit(request, content_id):
    item = get_object_or_404(EventContent.objects.select_related("event"), pk=content_id)
    old_image_name = item.image_file.name if item.image_file else ""
    form = EventContentForm(request.POST or None, request.FILES or None, instance=item)
    if item.kind == EventContent.Kind.PHOTO:
        form.fields["image_alt"].required = True
    if item.kind in (EventContent.Kind.SPEAKER, EventContent.Kind.AGENDA, EventContent.Kind.DEMO):
        form.fields["title"].required = True
    if item.kind == EventContent.Kind.TESTIMONIAL:
        form.fields["body"].required = True
    valid = form.is_valid() if request.method == "POST" else False
    if valid:
        item = form.save()
        new_image_name = item.image_file.name if item.image_file else ""
        if old_image_name and old_image_name != new_image_name:
            try:
                default_storage.delete(old_image_name)
            except Exception:
                logger.exception("Could not remove replaced event image")
                messages.warning(request, "The content was updated, but the previous image file could not be removed.")
        messages.success(request, "Event content updated.")
        return redirect("organizer_event_content", event_id=item.event_id)
    return render(request, "events/organizer_content_form.html", {
        "event": item.event, "form": form, "page_title": f"Edit {item.get_kind_display().lower()}",
    })


@user_passes_test(lambda user: user.is_active and user.is_staff, login_url="admin:login")
def organizer_content_delete(request, content_id):
    item = get_object_or_404(EventContent.objects.select_related("event"), pk=content_id)
    if request.method == "POST":
        event_id = item.event_id
        try:
            item.delete()
        except Exception:
            logger.exception("Could not remove deleted event image")
            messages.error(request, "The image file could not be removed. The event content was kept so you can retry.")
            return redirect("organizer_event_content", event_id=event_id)
        messages.success(request, "Event content removed.")
        return redirect("organizer_event_content", event_id=event_id)
    return render(request, "events/organizer_content_delete.html", {"item": item})


def event_content_image(request, filename):
    image_path = f"event-content/{filename}"
    items = EventContent.objects.filter(image_file=image_path)
    if not (request.user.is_authenticated and request.user.is_active and request.user.is_staff):
        items = items.filter(is_published=True)
    item = items.first()
    if not item or not item.image_file:
        raise Http404
    try:
        image = item.image_file.open("rb")
    except OSError as exc:
        logger.exception("Could not open published event image")
        raise Http404 from exc
    response = FileResponse(
        image,
        content_type=guess_type(item.image_file.name)[0] or "application/octet-stream",
    )
    response["X-Content-Type-Options"] = "nosniff"
    patch_cache_control(
        response,
        public=item.is_published,
        private=not item.is_published,
        max_age=31536000 if item.is_published else 0,
        immutable=item.is_published,
    )
    return response


def registration_complete(request, slug, code):
    event = get_object_or_404(EventEdition, slug=slug, published=True)
    registration = get_object_or_404(Registration, event=event, checkin_code=code)
    return render(request, "events/complete.html", {"event":event,"registration":registration})


def event_detail(request, slug):
    event = get_object_or_404(EventEdition, slug=slug, published=True, status=EventEdition.Status.PUBLISHED)
    next_event = next_published_event(event.pk) if event.has_ended else None
    content_items = list(event.content_items.filter(is_published=True))
    speakers = [
        item for item in content_items if item.kind == EventContent.Kind.SPEAKER
    ]
    for speaker in speakers:
        words = speaker.body.split()
        speaker.bio_preview = " ".join(words[:50])
        speaker.bio_remaining = " ".join(words[50:])
    return render(
        request,
        "events/event.html",
        {
            "event": event,
            "next_event": next_event,
            "speakers": speakers,
            "agenda_items": [
                item for item in content_items if item.kind == EventContent.Kind.AGENDA
            ],
            "featured_demos": [
                item for item in content_items if item.kind == EventContent.Kind.DEMO
            ],
            "attendee_stories": [
                item
                for item in content_items
                if item.kind == EventContent.Kind.TESTIMONIAL
            ],
            "event_photos": [
                item for item in content_items if item.kind == EventContent.Kind.PHOTO
            ],
        },
    )
