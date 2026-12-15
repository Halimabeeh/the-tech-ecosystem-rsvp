import csv
from django.contrib import admin, messages
from django.http import HttpResponse
from django.utils.html import format_html
from .models import Challenge, HackathonCycle, PrizePackage, TeamApplication, TeamMember
from .notifications import send_application_status_email

@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ("title", "focus_area", "is_active", "display_order")
    list_editable = ("is_active", "display_order")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "description", "focus_area", "context", "priority_areas", "expected_outcomes")
    fieldsets = (
        ("Challenge card", {"fields": ("title", "slug", "focus_area", "description")}),
        ("Portfolio details", {"fields": ("context", "priority_areas", "expected_outcomes", "potential_partners", "design_considerations"), "description": "Partner and sponsor names are confirmed for the Hackathon overall. Their placement against a challenge reflects thematic relevance only; it does not promise a project-specific role."}),
        ("Publishing", {"fields": ("is_active", "display_order")}),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        formfield = super().formfield_for_dbfield(db_field, request, **kwargs)
        if db_field.name == "potential_partners":
            formfield.label = "Confirmed partners and sponsors (thematic fit)"
            formfield.help_text = "Comma-separated list. Use confirmed Hackathon organizations only; placement here shows thematic relevance, not a commitment to a specific team or project."
        return formfield

@admin.register(HackathonCycle)
class HackathonCycleAdmin(admin.ModelAdmin):
    list_display = ("name", "applications_open_from", "applications_close_on", "applications_enabled", "venue_name")
    fieldsets = (
        ("Event", {"fields": ("name", "venue_name", "venue_address", "programme_starts", "programme_ends")}),
        ("Application window", {"fields": ("applications_open_from", "applications_close_on", "deadline_note", "applications_enabled"), "description": "The displayed opening date is 16 December 2026 and the deadline is 17 January 2027. Enabling applications opens the form immediately, even before the displayed date; the deadline still closes it."}),
    )
    readonly_fields = ("updated_at",)
    def has_add_permission(self, request):
        return not HackathonCycle.objects.exists()
    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(PrizePackage)
class PrizePackageAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "show_publicly", "display_order", "updated_at")
    list_editable = ("show_publicly", "display_order")
    list_filter = ("show_publicly", "category")
    ordering = ("display_order",)
    fields = ("category", "title", "details", "display_order", "show_publicly", "updated_at")
    readonly_fields = ("updated_at",)

class MemberInline(admin.TabularInline):
    model = TeamMember
    extra = 0
    readonly_fields = ("age_display",)
    fields = ("full_name", "date_of_birth", "age_display", "occupation", "state", "local_government_area", "is_team_lead", "guardian_name", "guardian_contact", "guardian_consent")

    @admin.display(description="Age today")
    def age_display(self, obj):
        return obj.age_on() if obj and obj.date_of_birth else "—"

@admin.action(description="Mark selected applications as finalist (max. 10 teams)")
def mark_finalists(modeladmin, request, queryset):
    current = TeamApplication.objects.filter(status=TeamApplication.Status.FINALIST).count()
    slots = max(0, 10 - current)
    candidates = queryset.exclude(status=TeamApplication.Status.FINALIST)
    count = candidates.count()
    if count > slots:
        modeladmin.message_user(request, f"Only {slots} finalist slot(s) remain; no applications were changed.", level=messages.ERROR)
        return
    for application in candidates:
        application.status = TeamApplication.Status.FINALIST
        application.pitch_award = TeamApplication.PitchAward.FINALIST
        application.full_clean()
        application.save(update_fields=["status", "pitch_award", "updated_at"])
        if not send_application_status_email(application):
            modeladmin.message_user(request, f"Finalist email delivery failed for {application.team_name}; use the resend email action after checking mail settings.", level=messages.WARNING)
    modeladmin.message_user(request, f"Marked {count} team(s) as finalists.")

@admin.action(description="Resend current status email to selected team leads")
def resend_status_emails(modeladmin, request, queryset):
    sent = failed = 0
    for application in queryset:
        if send_application_status_email(application):
            sent += 1
        else:
            failed += 1
    if sent:
        modeladmin.message_user(request, f"Sent {sent} status email(s).")
    if failed:
        modeladmin.message_user(request, f"Email delivery failed for {failed} team(s). Check the mail service and logs.", level=messages.ERROR)


@admin.action(description="Export selected applications as CSV")
def export_applications(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="hackathon-applications.csv"'
    writer = csv.writer(response)
    writer.writerow(["Reference", "Team", "Email", "Challenge", "Project", "Status", "Submitted", "Members"])
    for app in queryset.select_related("challenge").prefetch_related("members"):
        writer.writerow([app.reference.hex[:10].upper(), app.team_name, app.team_lead_email, app.challenge.title, app.project_title, app.get_status_display(), app.submitted_at.isoformat(), "; ".join(f"{m.full_name} (age {m.age_on()})" for m in app.members.all())])
    return response

@admin.register(TeamApplication)
class TeamApplicationAdmin(admin.ModelAdmin):
    list_display = ("team_name", "project_title", "challenge", "status", "member_count", "score", "pitch_award", "submitted_at")
    list_filter = ("status", "challenge", "pitch_award", "submitted_at")
    search_fields = ("team_name", "team_lead_email", "project_title", "members__full_name")
    readonly_fields = ("reference", "submitted_at", "updated_at", "private_proposal_link")
    fields = ("reference", "team_name", "team_lead_email", "team_lead_phone", "challenge", "project_title", "project_summary", "problem_and_beneficiaries", "technology_approach", "technology_stack", "data_sources", "community_reach", "private_proposal_link", "status", "score", "reviewer_notes", "pitch_award", "finalist_recognition", "submitted_at", "updated_at")
    inlines = [MemberInline]
    actions = [mark_finalists, resend_status_emails, export_applications]
    list_per_page = 50

    def has_add_permission(self, request):
        # Applications are created only through the public form.
        return False

    @admin.display(description="Proposal PDF")
    def private_proposal_link(self, obj):
        if obj and obj.proposal_pdf:
            return format_html('<a href="/organizer/proposals/{}/">Download securely</a>', obj.pk)
        return "No PDF uploaded"

    def save_model(self, request, obj, form, change):
        obj.full_clean()
        previous = TeamApplication.objects.filter(pk=obj.pk).values("status", "pitch_award", "finalist_recognition").first() if change else None
        super().save_model(request, obj, form, change)
        notification_changed = previous and any(
            previous[field] != getattr(obj, field)
            for field in ("status", "pitch_award", "finalist_recognition")
        )
        if notification_changed and not send_application_status_email(obj):
            self.message_user(
                request,
                "The application status was saved, but its email update could not be delivered. Check the mail service and logs; you can retry with the resend status email action.",
                level=messages.WARNING,
            )

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for obj in instances:
            obj.full_clean()
            obj.save()
        formset.save_m2m()


admin.site.site_header = "The Hackathon · Brought to you by MIHub"
admin.site.site_title = "The Hackathon admin"
admin.site.index_title = "MIHub 5th Anniversary Series · Event 4 of 4"
admin.site.index_template = "admin/hackathon_dashboard.html"
