from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Comment, Day, Note, Profile, Resource, Scorecard, Submission, Task, Week


class SignupForm(UserCreationForm):
    start_date = forms.DateField(initial=timezone.localdate, widget=forms.DateInput(attrs={"type": "date"}),
                                 help_text="Your Day 1. Today is fine; you can change it later.")
    invite_code = forms.CharField(required=False, help_text="Only needed if this site asks for one.")

    def clean_invite_code(self):
        code = self.cleaned_data.get("invite_code", "").strip()
        if settings.INVITE_CODE and code != settings.INVITE_CODE:
            raise forms.ValidationError("That invite code isn't right.")
        return code

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        if not settings.INVITE_CODE:
            del self.fields["invite_code"]


class DayForm(forms.ModelForm):
    class Meta:
        model = Day
        fields = ["title", "kind", "hours", "learn", "do", "plus", "readme", "folder"]
        widgets = {"learn": forms.Textarea(attrs={"rows": 3}), "do": forms.Textarea(attrs={"rows": 4}),
                   "readme": forms.Textarea(attrs={"rows": 12})}


class WeekForm(forms.ModelForm):
    class Meta:
        model = Week
        fields = ["title", "fun_name", "short", "phase", "why", "done_when", "spend", "skim", "skip",
                  "outcomes", "paper_title", "paper_url", "readme"]
        widgets = {"why": forms.Textarea(attrs={"rows": 3}), "outcomes": forms.Textarea(attrs={"rows": 3}),
                   "readme": forms.Textarea(attrs={"rows": 14})}


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ["name", "url", "kind", "note"]


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["text"]


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ["text"]
        labels = {"text": "My notes (only you see these)"}
        widgets = {"text": forms.Textarea(attrs={"rows": 6, "placeholder": "What you learned, what broke, links that helped…"})}


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ["title", "link", "notes", "file"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        if not settings.ALLOW_UPLOADS:
            del self.fields["file"]

    def clean(self):
        data = super().clean()
        if not (data.get("link") or data.get("notes") or data.get("file")):
            raise forms.ValidationError("Add a link, some notes or a file so there's something to review.")
        f = data.get("file")
        if f and getattr(f, "size", 0) > 10 * 1024 * 1024:
            raise forms.ValidationError("Files must be 10 MB or smaller. Link to bigger ones instead.")
        return data


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        labels = {"text": "Feedback"}
        widgets = {"text": forms.Textarea(attrs={"rows": 3})}


class ScorecardForm(forms.ModelForm):
    class Meta:
        model = Scorecard
        fields = ["shipped", "paper", "posts", "applications", "hours", "blocker"]


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["start_date", "github"]
        widgets = {"start_date": forms.DateInput(attrs={"type": "date"})}
        help_texts = {"start_date": "Moving this shifts which day counts as today. Your ticks stay put."}


class BuddyForm(forms.Form):
    username = forms.CharField(label="Add a buddy by username")

    def clean_username(self):
        name = self.cleaned_data["username"].strip()
        try:
            return get_user_model().objects.get(username__iexact=name, is_active=True)
        except get_user_model().DoesNotExist:
            raise forms.ValidationError("No one with that username.")
