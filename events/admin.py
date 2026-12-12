import csv
from django.contrib import admin
from django.http import HttpResponse
from .models import EventContent, EventEdition, Registration


class EventContentInline(admin.StackedInline):
    model = EventContent
    extra = 0
    content_kind = None
    verbose_name = "content item"
    verbose_name_plural = "Event content"
    fields = (
        "kind",
        "title",
        "body",
        "attribution",
        "role",
        "starts_at",
        ("image_file", "image_alt"),
        "image_url",
        ("sort_order", "is_published"),
    )


    def get_queryset(self, request):
        return super().get_queryset(request).filter(kind=self.content_kind)

    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == "kind" and self.content_kind:
            kwargs["choices"] = [
                (self.content_kind, EventContent.Kind(self.content_kind).label)
            ]
            kwargs["initial"] = self.content_kind
        return super().formfield_for_choice_field(db_field, request, **kwargs)


class SpeakerInline(EventContentInline):
    content_kind = EventContent.Kind.SPEAKER
    verbose_name = "speaker"
    verbose_name_plural = "Speakers"


class AgendaInline(EventContentInline):
    content_kind = EventContent.Kind.AGENDA
    verbose_name = "agenda item"
    verbose_name_plural = "Schedule"


class FeaturedDemoInline(EventContentInline):
    content_kind = EventContent.Kind.DEMO
    verbose_name = "featured demo"
    verbose_name_plural = "Featured demos"


class AttendeeStoryInline(EventContentInline):
    content_kind = EventContent.Kind.TESTIMONIAL
    verbose_name = "attendee story"
    verbose_name_plural = "Attendee stories"


class EventPhotoInline(EventContentInline):
    content_kind = EventContent.Kind.PHOTO
    verbose_name = "event photo"
    verbose_name_plural = "Event photos"


@admin.register(EventEdition)
class EventEditionAdmin(admin.ModelAdmin):
    list_display = ("title", "edition_label", "starts_at", "status", "published")
    list_filter = ("status", "published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "edition_label", "venue_name")
    inlines = (
        SpeakerInline,
        AgendaInline,
        FeaturedDemoInline,
        AttendeeStoryInline,
        EventPhotoInline,
    )

@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "event", "status", "created_at", "checked_in_at")
    list_filter = ("event", "status", "interest", "updates_opt_in")
    search_fields = ("name", "email", "phone")
    readonly_fields = ("checkin_code", "created_at", "confirmation_sent_at")
    actions = ["mark_checked_in", "export_attendees"]
    @admin.action(description="Mark selected registrations as checked in now")
    def mark_checked_in(self, request, queryset):
        queryset.update(checked_in_at=__import__("django.utils.timezone", fromlist=["now"]).now())

    @admin.action(description="Export selected attendees as CSV")
    def export_attendees(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = "attachment; filename=tech-ecosystem-attendees.csv"
        writer = csv.writer(response)
        writer.writerow(["Name", "Email", "Phone", "Interest", "Status", "Registered", "Checked in"])
        for row in queryset.select_related("event"):
            writer.writerow([row.name, row.email, row.phone, row.get_interest_display(), row.get_status_display(), row.created_at.isoformat(), row.checked_in_at.isoformat() if row.checked_in_at else ""])
        return response
