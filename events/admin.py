import csv
from django.contrib import admin
from django.http import HttpResponse
from .models import EventContent, EventEdition, Registration


class EventContentInline(admin.StackedInline):
    model = EventContent
    extra = 0
    fields = (
        "kind",
        "title",
        "body",
        "attribution",
        "role",
        "starts_at",
        ("image_url", "image_alt"),
        ("sort_order", "is_published"),
    )

@admin.register(EventEdition)
class EventEditionAdmin(admin.ModelAdmin):
    list_display = ("title", "edition_label", "starts_at", "status", "published")
    list_filter = ("status", "published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "edition_label", "venue_name")
    inlines = (EventContentInline,)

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
