from django import forms
from .models import Registration

class RegistrationForm(forms.ModelForm):
    privacy_acknowledged = forms.BooleanField(label="I agree that MIHub may use these details to manage my event registration.", required=True)
    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    class Meta:
        model = Registration
        fields = ["name", "email", "phone", "interest", "accessibility_notes", "updates_opt_in"]
        widgets = {"name": forms.TextInput(attrs={"autocomplete":"name","placeholder":"Your name"}), "email":forms.EmailInput(attrs={"autocomplete":"email","placeholder":"you@example.com"}), "phone":forms.TextInput(attrs={"autocomplete":"tel","placeholder":"Optional"}), "accessibility_notes":forms.TextInput(attrs={"placeholder":"Anything we should arrange for you? (optional)"})}
        labels = {"name":"Full name", "email":"Email address", "phone":"Phone or WhatsApp (optional)", "interest":"What best describes you? (optional)", "accessibility_notes":"Accessibility or attendance needs (optional)", "updates_opt_in":"Send me future MIHub event and opportunity updates"}
