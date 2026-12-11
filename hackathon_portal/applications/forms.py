from django import forms
from django.core.exceptions import ValidationError
from django.forms import formset_factory
from django.utils import timezone
from .models import Challenge, TeamApplication, TeamMember

class TeamApplicationForm(forms.ModelForm):
    privacy_acknowledged = forms.BooleanField(label="I have read the privacy notice and confirm the information is accurate.")

    class Meta:
        model = TeamApplication
        fields = ["team_name", "team_lead_email", "team_lead_phone", "challenge", "project_title", "project_summary", "problem_and_beneficiaries", "technology_approach", "technology_stack", "data_sources", "community_reach", "proposal_pdf"]
        labels = {
            "team_lead_email": "Team lead email (we will send your receipt here)",
            "project_summary": "Project summary (what will you build?)",
            "problem_and_beneficiaries": "Problem and who benefits",
            "technology_approach": "How will it work and how will you build it?",
            "technology_stack": "What technology stack or tools will you use?",
            "data_sources": "What data will you need and where will it come from?",
            "community_reach": "How will people in villages and underserved communities access and use it?",
            "proposal_pdf": "Project proposal PDF (required; maximum 10 MB)",
        }
        help_texts = {
            "technology_approach": "Describe the user journey, main features, how the parts fit together, and a realistic step-by-step build plan. Finalist teams should be prepared to demonstrate a working prototype or proof of concept at the final pitch; MIHub will confirm the exact requirements with finalists.",
            "technology_stack": "Name the devices, software, platforms, connectivity, and technical skills you expect to need. Explain why they fit the problem and your users.",
            "data_sources": "Identify the information your solution needs, where it will come from, how you will obtain permission, and how you will protect people’s privacy.",
            "community_reach": "Explain how your intended users will discover and access the solution, including plans for low connectivity, low-cost devices, language, accessibility, and local partners where relevant.",
        }
        widgets = {"project_summary": forms.Textarea(attrs={"rows": 3}), "problem_and_beneficiaries": forms.Textarea(attrs={"rows": 3}), "technology_approach": forms.Textarea(attrs={"rows": 5}), "technology_stack": forms.Textarea(attrs={"rows": 4}), "data_sources": forms.Textarea(attrs={"rows": 4}), "community_reach": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["challenge"].queryset = Challenge.objects.filter(is_active=True)
        self.fields["team_lead_phone"].required = False

    def clean_proposal_pdf(self):
        upload = self.cleaned_data.get("proposal_pdf")
        if upload:
            if upload.size > 10 * 1024 * 1024:
                raise ValidationError("The proposal PDF must be 10 MB or smaller.")
            if upload.read(5) != b"%PDF-":
                raise ValidationError("Please upload a PDF file.")
            upload.seek(0)
        return upload

class TeamMemberForm(forms.ModelForm):
    class Meta:
        model = TeamMember
        fields = ["full_name", "date_of_birth", "occupation", "state", "local_government_area", "guardian_name", "guardian_contact", "guardian_consent"]
        labels = {
            "full_name": "Full name", "date_of_birth": "Date of birth", "local_government_area": "Local government area",
            "guardian_name": "Parent/guardian name (required if under 18)",
            "guardian_contact": "Parent/guardian contact (required if under 18)",
            "guardian_consent": "Parent/guardian has agreed to this application and the privacy notice (required if under 18)",
        }
        widgets = {"date_of_birth": forms.DateInput(attrs={"type": "date"}), "guardian_consent": forms.CheckboxInput()}

    def clean(self):
        cleaned = super().clean()
        dob = cleaned.get("date_of_birth")
        if not dob:
            return cleaned
        today = timezone.localdate()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if age < 16 or age > 30:
            self.add_error("date_of_birth", "Each team member must be between 16 and 30 years old on the application date.")
        if age < 18 and not (cleaned.get("guardian_name") and cleaned.get("guardian_contact") and cleaned.get("guardian_consent")):
            raise ValidationError("Applicants under 18 need parent/guardian details and consent.")
        return cleaned

TeamMemberFormSet = formset_factory(TeamMemberForm, extra=0, min_num=1, max_num=4, validate_min=True, validate_max=True)
