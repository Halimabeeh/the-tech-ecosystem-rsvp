from django.db.models import Count

from .models import Challenge, HackathonCycle, TeamApplication


def hackathon_admin_dashboard(request):
    if not request.path.startswith("/admin/"):
        return {}

    counts = {
        row["status"]: row["count"]
        for row in TeamApplication.objects.values("status").annotate(count=Count("id"))
    }
    return {
        "hackathon_dashboard": {
            "total": sum(counts.values()),
            "received": counts.get(TeamApplication.Status.RECEIVED, 0),
            "under_review": counts.get(TeamApplication.Status.UNDER_REVIEW, 0),
            "accepted": counts.get(TeamApplication.Status.ACCEPTED, 0),
            "finalists": counts.get(TeamApplication.Status.FINALIST, 0),
            "not_selected": counts.get(TeamApplication.Status.NOT_SELECTED, 0),
            "active_challenges": Challenge.objects.filter(is_active=True).count(),
            "cycle": HackathonCycle.objects.first(),
            "recent": TeamApplication.objects.select_related("challenge").prefetch_related("members")[:6],
        }
    }
