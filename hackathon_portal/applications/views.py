from django.conf import settings
from django.db import transaction
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import TeamApplicationForm, TeamMemberFormSet
from .models import Challenge, HackathonCycle, PrizePackage, TeamApplication
from .notifications import send_application_status_email

def home(request):
    cycle = HackathonCycle.current()
    today = timezone.localdate()
    preview_mode = settings.DEBUG and settings.LOCAL_PREVIEW_MODE
    before_deadline = cycle.applications_close_on is not None and today <= cycle.applications_close_on
    # The organizer toggle is the actual release switch. The public start date
    # remains the announced opening date, but organizers can open the form early
    # for private testing or early intake without changing that displayed date.
    is_open = (preview_mode or (cycle.applications_enabled and before_deadline)) and (settings.DEBUG or settings.PROPOSAL_STORAGE_CONFIGURED)
    if not is_open:
        return render(request, "applications/closed.html", {"cycle": cycle, "prizes": PrizePackage.objects.filter(show_publicly=True).exclude(details="")}, status=200)
    if request.method == "POST":
        form = TeamApplicationForm(request.POST, request.FILES)
        members = TeamMemberFormSet(request.POST, prefix="members")
        if form.is_valid() and members.is_valid():
            active = [f for f in members if f.cleaned_data and not f.cleaned_data.get("DELETE")]
            with transaction.atomic():
                application = form.save(commit=False)
                application.save()
                for position, member_form in enumerate(active):
                    member = member_form.save(commit=False)
                    member.application = application
                    member.is_team_lead = position == 0
                    member.save()
            request.session["hackathon_receipt_email_sent"] = send_application_status_email(application)
            return redirect("application_received", reference=application.reference)
    else:
        form = TeamApplicationForm()
        members = TeamMemberFormSet(prefix="members")
    return render(request, "applications/apply.html", {"form": form, "members": members, "challenges": Challenge.objects.filter(is_active=True), "cycle": cycle, "prizes": PrizePackage.objects.filter(show_publicly=True).exclude(details="")})

def received(request, reference):
    application = get_object_or_404(TeamApplication, reference=reference)
    email_sent = request.session.pop("hackathon_receipt_email_sent", None)
    return render(request, "applications/received.html", {"application": application, "receipt": str(reference).upper(), "email_sent": email_sent})

def status_lookup(request):
    result = None
    prize = None
    error = ""
    if request.method == "POST":
        token = request.POST.get("reference", "").strip().replace("-", "")
        try:
            ref = __import__("uuid").UUID(token)
            result = TeamApplication.objects.filter(reference=ref).first()
            if result is None:
                error = "We couldn't find that reference. Check the code in your receipt email."
            elif result.status == TeamApplication.Status.FINALIST:
                prize = PrizePackage.objects.filter(category=result.pitch_award).exclude(details="").first()
        except ValueError:
            error = "We couldn't find that reference. Check the code in your receipt email."
    return render(request, "applications/status.html", {"result": result, "prize": prize, "error": error})

def private_proposal(request, application_id):
    if not request.user.is_staff:
        return HttpResponseForbidden()
    application = get_object_or_404(TeamApplication, pk=application_id)
    if not application.proposal_pdf:
        return HttpResponse(status=404)
    response = HttpResponse(application.proposal_pdf.open("rb"), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="proposal-{application.reference.hex[:10]}.pdf"'
    response["X-Content-Type-Options"] = "nosniff"
    return response
