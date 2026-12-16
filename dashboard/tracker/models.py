"""Data model.

Official curriculum: Week -> Day, plus official Resources (owner is empty). Maintainers (staff) edit it.
Personal layer: each learner's ticks, own tasks, own resources, notes, submissions and scorecards.
Learners pick their own start date, so "Day 1" is whenever they begin.
"""
import datetime

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone

User = settings.AUTH_USER_MODEL
DAYS_PER_WEEK = 7


class Week(models.Model):
    number = models.PositiveSmallIntegerField(unique=True)
    title = models.CharField(max_length=120)
    fun_name = models.CharField(max_length=60, blank=True)
    short = models.CharField("timeline label", max_length=20, blank=True)
    phase = models.CharField(max_length=40)
    why = models.TextField("why it matters", blank=True)
    spend = models.CharField("spend time on", max_length=200, blank=True)
    skim = models.CharField(max_length=200, blank=True)
    skip = models.CharField(max_length=200, blank=True)
    outcomes = models.TextField("you'll be able to", blank=True)
    done_when = models.CharField(max_length=200, blank=True)
    paper_title = models.CharField("paper of the week", max_length=200, blank=True)
    paper_url = models.URLField(blank=True)
    readme = models.TextField(blank=True, help_text="Markdown")

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return f"Week {self.number}: {self.title}"

    def get_absolute_url(self):
        return reverse("week", args=[self.number])


class Day(models.Model):
    KINDS = [("day", "Study day"), ("project", "Project day"), ("review", "Review day")]
    week = models.ForeignKey(Week, on_delete=models.CASCADE, related_name="days")
    position = models.PositiveSmallIntegerField(help_text="1-7 within the week")
    title = models.CharField(max_length=160)
    kind = models.CharField(max_length=10, choices=KINDS, default="day")
    hours = models.PositiveSmallIntegerField(default=3)
    learn = models.TextField(blank=True)
    do = models.TextField(blank=True)
    plus = models.CharField(max_length=300, blank=True)
    readme = models.TextField(blank=True, help_text="Markdown")
    folder = models.CharField("repo folder", max_length=200, blank=True)

    class Meta:
        ordering = ["week__number", "position"]
        constraints = [models.UniqueConstraint(fields=["week", "position"], name="one_day_per_slot")]

    def __str__(self):
        return f"W{self.week.number} D{self.position}: {self.title}"

    @property
    def index(self):
        """0-based position in the whole plan."""
        return (self.week.number - 1) * DAYS_PER_WEEK + self.position - 1

    def get_absolute_url(self):
        return reverse("day", args=[self.pk])

    @property
    def time_options(self):
        if self.kind == "project":
            return [("Day", "10:00–15:00"), ("Night", "20:00–01:00")]
        if self.kind == "review":
            return [("Any time", "1 hour")]
        return [("Morning", "09:30–12:30"), ("Night", "22:00–01:00")]

    def checklist(self, user=None, tasks=None):
        """(key, label, text) for every tickable item: official ones plus the user's own tasks."""
        items = [("learn", "Learn", self.learn), ("do", "Do", self.do)]
        if self.plus:
            items.append(("plus", "Plus", self.plus))
        if tasks is None and user is not None:
            tasks = [t for t in self.tasks.all() if t.owner_id == user.pk]
        for t in tasks or []:
            items.append((f"x{t.pk}", "My task", t.text))
        return [i for i in items if i[2]]


class StudyGroup(models.Model):
    """A small group (up to MAX_MEMBERS) who see each other's progress and review each other's work."""
    MAX_MEMBERS = 4
    name = models.CharField(max_length=60)
    code = models.CharField(max_length=12, unique=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="+")
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def members(self):
        from django.contrib.auth import get_user_model
        return get_user_model().objects.filter(profile__group=self, is_active=True).order_by("username")

    @staticmethod
    def new_code():
        import secrets
        return secrets.token_urlsafe(6)[:8].replace("-", "x").replace("_", "y")


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    start_date = models.DateField(default=timezone.localdate, help_text="Your Day 1")
    github = models.CharField("GitHub username", max_length=40, blank=True)
    group = models.ForeignKey(StudyGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name="profiles")
    email_updates = models.BooleanField("email me about curriculum changes", default=False)
    show_in_community = models.BooleanField("show my username, week and streak on the community page", default=False)
    consented_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user}"

    def date_of(self, day):
        return self.start_date + datetime.timedelta(days=day.index)

    def today_index(self, total):
        i = (timezone.localdate() - self.start_date).days
        return max(0, min(i, total - 1))


class Task(models.Model):
    """A learner's own extra task on a day. Only they see it."""
    day = models.ForeignKey(Day, on_delete=models.CASCADE, related_name="tasks")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tasks")
    text = models.CharField(max_length=300)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created"]

    def __str__(self):
        return self.text


class Resource(models.Model):
    """Official when owner is empty (maintainers edit); otherwise a learner's own."""
    KINDS = [("core", "Core"), ("reference", "Reference"), ("optional", "Optional")]
    week = models.ForeignKey(Week, on_delete=models.CASCADE, related_name="resources")
    day = models.ForeignKey(Day, on_delete=models.CASCADE, related_name="resources", null=True, blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name="resources")
    key = models.SlugField("curriculum key", max_length=40, blank=True, help_text="Official resources only")
    name = models.CharField(max_length=160)
    url = models.URLField(blank=True)
    kind = models.CharField(max_length=10, choices=KINDS, default="optional")
    note = models.CharField(max_length=200, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["kind", "created"]

    def __str__(self):
        return self.name

    @staticmethod
    def visible_to(user):
        return Resource.objects.filter(Q(owner__isnull=True) | Q(owner=user))

    def can_edit(self, user):
        return self.owner_id == user.pk if self.owner_id else user.is_staff


class Note(models.Model):
    """A learner's private notes on a day."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notes")
    day = models.ForeignKey(Day, on_delete=models.CASCADE, related_name="notes")
    text = models.TextField(blank=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "day"], name="one_note_per_day")]

    def __str__(self):
        return f"{self.user} · {self.day}"


class Tick(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ticks")
    day = models.ForeignKey(Day, on_delete=models.CASCADE, related_name="ticks")
    item = models.CharField(max_length=20)
    created = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "day", "item"], name="one_tick_per_item")]

    def __str__(self):
        return f"{self.user} · {self.day} · {self.item}"


class Submission(models.Model):
    STATUS = [("submitted", "Submitted"), ("changes", "Needs changes"), ("approved", "Approved")]
    day = models.ForeignKey(Day, on_delete=models.CASCADE, related_name="submissions")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="submissions")
    title = models.CharField(max_length=160)
    link = models.URLField("link (PR, commit, repo or video)", blank=True)
    notes = models.TextField("notes: what you did, what broke, what's next", blank=True)
    file = models.FileField(upload_to="submissions/%Y/%m/", blank=True, help_text="Optional, up to 10 MB")
    VISIBILITY = [("group", "My study group"), ("public", "Everyone (community hub)")]
    status = models.CharField(max_length=10, choices=STATUS, default="submitted")
    visibility = models.CharField("who can see it", max_length=10, choices=VISIBILITY, default="group")
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("submission", args=[self.pk])


class Comment(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created"]

    def __str__(self):
        return f"{self.user} on {self.submission}"


class Scorecard(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="scorecards")
    week = models.ForeignKey(Week, on_delete=models.CASCADE, related_name="scorecards")
    shipped = models.BooleanField("shipped the week's goal", default=False)
    paper = models.BooleanField("wrote a paper or reading note", default=False)
    posts = models.PositiveSmallIntegerField("LinkedIn posts", default=0)
    applications = models.PositiveSmallIntegerField(default=0)
    hours = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    blocker = models.CharField("one thing that slowed you down", max_length=300, blank=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "week"], name="one_scorecard_per_week")]

    def __str__(self):
        return f"{self.user} · week {self.week.number}"


class CheckIn(models.Model):
    """A weekly check-in: "this is what I've done this week"."""
    VISIBILITY = Submission.VISIBILITY
    week = models.ForeignKey(Week, on_delete=models.CASCADE, related_name="checkins")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="checkins")
    text = models.TextField("what you did this week")
    link = models.URLField(blank=True)
    visibility = models.CharField(max_length=10, choices=VISIBILITY, default="group")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.user} · week {self.week.number}"
