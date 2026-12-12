from django import forms
from django.conf import settings
from .models import EventContent, Registration

class RegistrationForm(forms.ModelForm):
    privacy_acknowledged = forms.BooleanField(label="I agree that MIHub may use these details to manage my event registration.", required=True)
    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    class Meta:
        model = Registration
        fields = ["name", "email", "phone", "interest", "accessibility_notes", "updates_opt_in"]
        widgets = {"name": forms.TextInput(attrs={"autocomplete":"name","placeholder":"Your name"}), "email":forms.EmailInput(attrs={"autocomplete":"email","placeholder":"you@example.com"}), "phone":forms.TextInput(attrs={"autocomplete":"tel","placeholder":"Optional"}), "accessibility_notes":forms.TextInput(attrs={"placeholder":"Anything we should arrange for you? (optional)"})}
        labels = {"name":"Full name", "email":"Email address", "phone":"Phone or WhatsApp (optional)", "interest":"What best describes you? (optional)", "accessibility_notes":"Accessibility or attendance needs (optional)", "updates_opt_in":"Send me future MIHub event and opportunity updates"}


class EventContentForm(forms.ModelForm):
    class Meta:
        model = EventContent
        fields = (
            "title", "body", "attribution", "role", "starts_at",
            "image_file", "image_url", "image_alt", "sort_order", "is_published",
        )
        widgets = {
            "body": forms.Textarea(attrs={"rows": 5}),
            "starts_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["title"].help_text = "For a speaker, enter their name. For a demo or schedule item, enter its title."
        self.fields["body"].help_text = "Short bio, session description, demo overview, or attendee story."
        self.fields["attribution"].help_text = "Optional credit or presenter name. Used for demos and attendee stories."
        self.fields["role"].help_text = "Optional role or organization. Used on speaker and attendee cards."
        self.fields["starts_at"].help_text = "Optional date and time for a schedule item."
        self.fields["image_file"].label = "Upload an image"
        if not settings.MEDIA_STORAGE_CONFIGURED:
            self.fields["image_file"].disabled = True
            self.fields["image_file"].help_text = (
                "Image uploads will be enabled after Cloudinary storage is configured for the live service. "
                "You can still use a direct image URL below."
            )
        self.fields["image_url"].label = "Image URL (optional)"
        self.fields["image_url"].help_text = "Use a direct public HTTPS image URL if you are not uploading a file."
        self.fields["sort_order"].help_text = "Lower numbers appear first when times are the same or unset."
        self.fields["is_published"].label = "Show this on the public event page"
