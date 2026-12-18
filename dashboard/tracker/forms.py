from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import CheckIn, Comment, Day, Note, Profile, Resource, Scorecard, Submission, Task, Week


class SignupForm(UserCreationForm):
    email = forms.EmailField(help_text="Used to recover your account and, only if you tick the box below, for curriculum updates. Never sold or shared.")
    start_date = forms.DateField(initial=timezone.localdate, widget=forms.DateInput(attrs={"type": "date"}),
                                 help_text="Your Day 1. Today is fine; you can change it later.")
    email_updates = forms.BooleanField(required=False, label="Email me when the curriculum changes (a few times a year)")
    show_in_community = forms.BooleanField(required=False, label="Show my username, current week and streak on the community page")
    agree = forms.BooleanField(label="I've read the privacy notice")
    invite_code = forms.CharField(required=False, help_text="Only needed if this site asks for one.")

    class Meta(UserCreationForm.Meta):
        fields = ["username", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("There's already an account with that email.")
        return email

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
        fields = ["title", "link", "notes", "file", "visibility"]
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


BRANCH_RE = r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,99}$"
GITHUB_RE = r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$"


class WeekSubmissionForm(forms.ModelForm):
    """One submission per learner per week: the branch they pushed."""
    github = forms.RegexField(GITHUB_RE, label="Your GitHub username", required=False,
                              error_messages={"invalid": "That isn't a valid GitHub username."})
    branch = forms.RegexField(BRANCH_RE, label="Branch you pushed",
                              error_messages={"invalid": "Use letters, numbers, dots, dashes and slashes only."})

    class Meta:
        model = Submission
        fields = ["branch", "notes", "visibility"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 5})}
        labels = {"notes": "Notes for your reviewers: what works, what broke, what to look at"}

    def __init__(self, *a, profile=None, **kw):
        super().__init__(*a, **kw)
        self.profile = profile
        if profile and profile.repo_url:
            del self.fields["github"]
        else:
            self.fields["github"].required = True
            self.fields["github"].help_text = "Saved to your account. Your fork is github.com/USERNAME/Get-cracked-in-robotics."
        self.order_fields(["github", "branch", "notes", "visibility"])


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
    email = forms.EmailField()

    class Meta:
        model = Profile
        fields = ["start_date", "github", "repo", "email_updates", "show_in_community"]
        widgets = {"start_date": forms.DateInput(attrs={"type": "date"})}
        help_texts = {"start_date": "Moving this shifts which day counts as today. Your ticks stay put."}


class CheckInForm(forms.ModelForm):
    class Meta:
        model = CheckIn
        fields = ["text", "link", "visibility"]
        labels = {"text": "What did you do this week?"}
        widgets = {"text": forms.Textarea(attrs={"rows": 3, "placeholder": "Built…, got stuck on…, next week I'll…"})}


class GroupForm(forms.Form):
    name = forms.CharField(max_length=60, label="Group name")


class JoinForm(forms.Form):
    code = forms.CharField(max_length=12, label="Group code")


class DeleteAccountForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput, label="Your password, to confirm")
