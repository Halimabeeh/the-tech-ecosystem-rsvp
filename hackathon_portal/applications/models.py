import uuid
from datetime import date
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Challenge(models.Model):
    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    focus_area = models.CharField(max_length=120, blank=True)
    description = models.TextField()
    context = models.TextField(blank=True)
    priority_areas = models.TextField(blank=True, help_text="One priority innovation area per line.")
    expected_outcomes = models.TextField(blank=True, help_text="One expected outcome per line.")
    potential_partners = models.TextField(blank=True, help_text="Potential partners identified in the portfolio; this does not mean they are confirmed partners.")
    design_considerations = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "title"]

    def __str__(self):
        return self.title


class HackathonCycle(models.Model):
    name = models.CharField(max_length=160, default="The Hackathon · MIHub 5th Anniversary Series")
    venue_name = models.CharField(max_length=160, default="MIHub")
    venue_address = models.CharField(max_length=240, blank=True)
    programme_starts = models.DateField(null=True, blank=True, help_text="Current portfolio programme dates begin 20 February 2027.")
    programme_ends = models.DateField(null=True, blank=True)
    applications_open_from = models.DateField(default=date(2026, 12, 16))
    applications_close_on = models.DateField(default=date(2027, 1, 17), null=True, blank=True, help_text="Submission deadline: 17 January 2027, 11:59 p.m. WAT. Update this date in admin if the schedule changes.")
    deadline_note = models.CharField(max_length=240, default="Submit by 11:59 p.m. WAT on the displayed deadline.")
    applications_enabled = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Hackathon cycle and application window"
        verbose_name_plural = "Hackathon cycle and application window"

    def __str__(self):
        return self.name

    @classmethod
    def current(cls):
        cycle, _ = cls.objects.get_or_create(pk=1)
        return cycle


class PrizePackage(models.Model):
    class Category(models.TextChoices):
        FIRST = "first", "First main award"
        SECOND = "second", "Second main award"
        THIRD = "third", "Third main award"
        FINALIST = "finalist", "Finalist recognition (other seven teams)"

    category = models.CharField(max_length=16, choices=Category.choices, unique=True)
    title = models.CharField(max_length=160)
    details = models.TextField(blank=True, help_text="Describe cash/in-kind prizes, certificates, support or other recognition. This copy may be shown publicly.")
    display_order = models.PositiveSmallIntegerField(default=0)
    show_publicly = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order"]
        verbose_name = "Prize and finalist recognition"
        verbose_name_plural = "Prizes and finalist recognition"

    def __str__(self):
        return self.title


def proposal_upload_path(instance, filename):
    return f"hackathon/proposals/{instance.reference}/{uuid.uuid4().hex}.pdf"


class TeamApplication(models.Model):
    class Status(models.TextChoices):
        RECEIVED = "received", "Received"
        UNDER_REVIEW = "under_review", "Under review"
        ACCEPTED = "accepted", "Accepted"
        FINALIST = "finalist", "Finalist"
        NOT_SELECTED = "not_selected", "Not selected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    class PitchAward(models.TextChoices):
        FIRST = "first", "1st main award"
        SECOND = "second", "2nd main award"
        THIRD = "third", "3rd main award"
        FINALIST = "finalist", "Finalist recognition"

    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    team_name = models.CharField(max_length=120)
    team_lead_email = models.EmailField()
    team_lead_phone = models.CharField(max_length=32, blank=True)
    challenge = models.ForeignKey(Challenge, on_delete=models.PROTECT, related_name="applications")
    project_title = models.CharField(max_length=180)
    project_summary = models.TextField(max_length=1800)
    problem_and_beneficiaries = models.TextField(max_length=1800)
    technology_approach = models.TextField(max_length=2400)
    technology_stack = models.TextField(max_length=1200)
    data_sources = models.TextField(max_length=1200)
    community_reach = models.TextField(max_length=1800)
    proposal_pdf = models.FileField(upload_to=proposal_upload_path, validators=[FileExtensionValidator(["pdf"])])
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RECEIVED, db_index=True)
    reviewer_notes = models.TextField(blank=True)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    pitch_award = models.CharField(max_length=16, choices=PitchAward.choices, blank=True)
    finalist_recognition = models.CharField(max_length=160, blank=True, help_text="Editable recognition for finalists outside the top three.")
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.team_name} ({self.get_status_display()})"

    @property
    def member_count(self):
        return self.members.count()

    @property
    def age_eligible(self):
        today = timezone.localdate()
        return all(16 <= m.age_on(today) <= 30 for m in self.members.all())

    def clean(self):
        super().clean()
        if self.status == self.Status.FINALIST and not self.pitch_award:
            self.pitch_award = self.PitchAward.FINALIST
        if self.status == self.Status.FINALIST and self.pk is not None:
            existing = TeamApplication.objects.filter(status=self.Status.FINALIST).exclude(pk=self.pk).count()
            if existing >= 10:
                raise ValidationError({"status": "There can be no more than ten finalist teams."})
        if self.pitch_award in {self.PitchAward.FIRST, self.PitchAward.SECOND, self.PitchAward.THIRD}:
            if self.status != self.Status.FINALIST:
                raise ValidationError({"pitch_award": "Main awards can only be assigned to finalist teams."})
            duplicate = TeamApplication.objects.filter(pitch_award=self.pitch_award).exclude(pk=self.pk).exists()
            if duplicate:
                raise ValidationError({"pitch_award": "This main award has already been assigned."})


class TeamMember(models.Model):
    application = models.ForeignKey(TeamApplication, on_delete=models.CASCADE, related_name="members")
    full_name = models.CharField(max_length=160)
    date_of_birth = models.DateField()
    occupation = models.CharField(max_length=120)
    state = models.CharField(max_length=80, default="Adamawa")
    local_government_area = models.CharField(max_length=100)
    is_team_lead = models.BooleanField(default=False)
    guardian_name = models.CharField(max_length=160, blank=True)
    guardian_contact = models.CharField(max_length=160, blank=True)
    guardian_consent = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_team_lead", "id"]

    def __str__(self):
        return self.full_name

    def age_on(self, on_date=None):
        on_date = on_date or timezone.localdate()
        return on_date.year - self.date_of_birth.year - ((on_date.month, on_date.day) < (self.date_of_birth.month, self.date_of_birth.day))

    def clean(self):
        super().clean()
        if self.date_of_birth:
            age = self.age_on(timezone.localdate())
            if age < 16 or age > 30:
                raise ValidationError({"date_of_birth": "Every team member must be 16–30 years old when applying."})
            if age < 18 and not (self.guardian_name and self.guardian_contact and self.guardian_consent):
                raise ValidationError("Applicants under 18 need a parent/guardian name, contact and consent.")
