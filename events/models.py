import uuid
from pathlib import Path
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models.signals import pre_delete
from django.dispatch import receiver
from django.utils import timezone


def validate_event_image_size(upload):
    # ModelForms validate existing ImageField values again on every edit.
    # Stored files are already validated at upload time; rechecking .size
    # would require a storage metadata lookup that Cloudinary storage does not
    # expose through Django's generic Storage interface.
    if getattr(upload, "_committed", False):
        return
    if upload.size > 8 * 1024 * 1024:
        raise ValidationError("Choose an image no larger than 8 MB.")


def event_content_image_path(instance, filename):
    extension = Path(filename).suffix.lower()
    return f"event-content/{uuid.uuid4().hex}{extension}"

class EventEdition(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        CLOSED = "closed", "Closed"
        ARCHIVED = "archived", "Archived"
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True)
    series_name = models.CharField(max_length=120, default="The Tech Ecosystem")
    edition_label = models.CharField(max_length=80, blank=True)
    summary = models.CharField(max_length=240, blank=True)
    description = models.TextField(blank=True)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    venue_name = models.CharField(max_length=180, blank=True)
    venue_address = models.TextField(blank=True)
    map_url = models.URLField(blank=True)
    capacity = models.PositiveIntegerField(null=True, blank=True)
    registration_opens_at = models.DateTimeField(null=True, blank=True)
    registration_closes_at = models.DateTimeField(null=True, blank=True)
    published = models.BooleanField(default=False)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    contact_email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["starts_at", "created_at"]
    def __str__(self):
        return f"{self.title}{' - ' + self.edition_label if self.edition_label else ''}"
    @property
    def has_started(self):
        return bool(self.starts_at and timezone.now() >= self.starts_at)
    @property
    def has_ended(self):
        end = self.ends_at or self.starts_at
        return bool(end and timezone.now() >= end)
    @property
    def is_registration_open(self):
        now = timezone.now()
        return (
            self.published
            and self.status == self.Status.PUBLISHED
            and (not self.starts_at or now < self.starts_at)
            and (not self.ends_at or now < self.ends_at)
            and (not self.registration_opens_at or now >= self.registration_opens_at)
            and (not self.registration_closes_at or now <= self.registration_closes_at)
        )
    @property
    def confirmed_count(self):
        return self.registrations.filter(status=Registration.Status.CONFIRMED).count()
    @property
    def available_spots(self):
        return None if self.capacity is None else max(0, self.capacity - self.confirmed_count)


class EventContent(models.Model):
    class Kind(models.TextChoices):
        SPEAKER = "speaker", "Speaker"
        AGENDA = "agenda", "Agenda item"
        DEMO = "demo", "Featured demo"
        TESTIMONIAL = "testimonial", "Attendee story"
        PHOTO = "photo", "Event photo"

    event = models.ForeignKey(
        EventEdition, on_delete=models.CASCADE, related_name="content_items"
    )
    kind = models.CharField(max_length=16, choices=Kind.choices)
    title = models.CharField(max_length=160, blank=True)
    body = models.TextField(blank=True)
    attribution = models.CharField(max_length=160, blank=True)
    role = models.CharField(max_length=180, blank=True)
    starts_at = models.DateTimeField(null=True, blank=True)
    image_url = models.URLField(
        blank=True,
        help_text="Optional direct image URL. The uploaded image is used when both are supplied.",
    )
    image_file = models.ImageField(
        upload_to=event_content_image_path,
        blank=True,
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"]), validate_event_image_size],
        help_text="Upload a JPG, PNG, or WebP image up to 8 MB.",
    )
    image_alt = models.CharField(max_length=180, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "starts_at", "id"]

    def __str__(self):
        return self.title or self.get_kind_display()

    def clean(self):
        super().clean()
        errors = {}
        if self.kind == self.Kind.PHOTO and not (self.image_file or self.image_url):
            errors["image_file"] = "Upload an image or provide a direct image URL."
        if self.kind == self.Kind.PHOTO and not self.image_alt.strip():
            errors["image_alt"] = "Add a short description for this event photo."
        if errors:
            raise ValidationError(errors)

    @property
    def image_src(self):
        if self.image_file:
            return self.image_file.url
        return self.image_url


@receiver(pre_delete, sender=EventContent)
def delete_event_content_image(sender, instance, **kwargs):
    if instance.image_file:
        instance.image_file.delete(save=False)


class Registration(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        WAITLISTED = "waitlisted", "Waitlisted"
        CANCELLED = "cancelled", "Cancelled"
    class Interest(models.TextChoices):
        STUDENT = "student", "Student"
        DEVELOPER = "developer", "Developer"
        DESIGNER = "designer", "Designer"
        FOUNDER = "founder", "Founder / entrepreneur"
        PROFESSIONAL = "professional", "Working professional"
        CAREER = "career", "Exploring tech careers"
        OTHER = "other", "Other"
    event = models.ForeignKey(EventEdition, on_delete=models.PROTECT, related_name="registrations")
    name = models.CharField(max_length=160)
    email = models.EmailField()
    phone = models.CharField(max_length=32, blank=True)
    interest = models.CharField(max_length=24, choices=Interest.choices, blank=True)
    accessibility_notes = models.CharField(max_length=300, blank=True)
    updates_opt_in = models.BooleanField(default=False)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.CONFIRMED)
    checkin_code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    confirmation_sent_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["event", "email"], name="unique_registration_per_event_email")]
    def __str__(self):
        return f"{self.name} - {self.event.title}"
