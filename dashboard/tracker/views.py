import datetime
import json
from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.db import connection
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, UpdateView

from . import progress
from .forms import (
    CheckInForm,
    CommentForm,
    DayForm,
    DeleteAccountForm,
    GroupForm,
    JoinForm,
    NoteForm,
    ProfileForm,
    ResourceForm,
    ScorecardForm,
    SignupForm,
    SubmissionForm,
    TaskForm,
    WeekForm,
    WeekSubmissionForm,
)
from .models import CheckIn, Day, Note, Resource, Scorecard, StudyGroup, Submission, Task, Tick, Week

User = get_user_model()


# ---------- public pages ----------

def health(request):
    """For the host's health check: app up and database reachable."""
    try:
        with connection.cursor() as c:
            c.execute("SELECT 1")
        return JsonResponse({"status": "ok"})
    except Exception:
        return JsonResponse({"status": "db unavailable"}, status=503)


def privacy(request):
    return render(request, "tracker/privacy.html")


def guide(request):
    return render(request, "tracker/guide.html")


def _throttle(request, scope, limit=10, minutes=15):
    """True if this IP has hit `limit` attempts of `scope` in the window."""
    ip = request.META.get("HTTP_X_FORWARDED_FOR", request.META.get("REMOTE_ADDR", "")).split(",")[0].strip()
    key = f"throttle:{scope}:{ip}"
    n = cache.get(key, 0)
    if request.method == "POST":
        cache.set(key, n + 1, minutes * 60)
    return n >= limit


class ThrottledLogin(LoginView):
    def post(self, request, *args, **kwargs):
        if _throttle(request, "login"):
            messages.error(request, "Too many attempts. Try again in 15 minutes.")
            return redirect("login")
        return super().post(request, *args, **kwargs)


def signup(request):
    if request.user.is_authenticated:
        return redirect("today")
    form = SignupForm(request.POST or None)
    if request.method == "POST":
        if _throttle(request, "signup", limit=5, minutes=60):
            messages.error(request, "Too many sign-ups from this network. Try again later.")
            return redirect("signup")
        if form.is_valid():
            user = form.save()
            prof = progress.profile_of(user)
            prof.start_date = form.cleaned_data["start_date"]
            prof.email_updates = form.cleaned_data["email_updates"]
            prof.show_in_community = form.cleaned_data["show_in_community"]
            prof.consented_at = timezone.now()
            prof.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}. This is your Day 1.")
            return redirect("today")
    return render(request, "registration/signup.html", {"form": form})


# ---------- visibility ----------

def can_see(viewer, owner, visibility="group"):
    return (visibility == "public" or viewer == owner or viewer.is_staff or progress.same_group(viewer, owner))


def visible_q(viewer, circle):
    """Things (submissions, check-ins) this viewer may see."""
    q = Q(user__in=circle) | Q(visibility="public")
    return Q() if viewer.is_staff else q


# ---------- learning pages ----------

def _resources_for(day, user):
    vis = Resource.visible_to(user)
    return list(vis.filter(day=day)) + list(vis.filter(week=day.week, day__isnull=True))


@login_required
def day_view(request, pk=None):
    days = progress.all_days()
    if not days:
        return render(request, "tracker/empty.html")
    me = request.user
    day = next((d for d in days if d.pk == pk), None) if pk else progress.current_day(me, days)
    if day is None:
        raise Http404
    prof = progress.profile_of(me)
    people = progress.circle_stats(me, days)
    circle = [p["user"] for p in people]
    my_tasks = list(Task.objects.filter(day=day, owner=me))
    ticks = Tick.objects.filter(day=day, user__in=circle).select_related("user")
    mine = {t.item for t in ticks if t.user_id == me.pk}
    who = {}
    for t in ticks:
        if t.user_id != me.pk:
            who.setdefault(t.item, []).append(t)
    checklist = [{"key": k, "label": lab, "text": txt, "done": k in mine, "who": who.get(k, []),
                  "task": next((t for t in my_tasks if f"x{t.pk}" == k), None)}
                 for k, lab, txt in day.checklist(tasks=my_tasks)]
    title = f"Suggestion for week {day.week.number}, day {day.position}: {day.title}"
    return render(request, "tracker/day.html", {
        "day": day, "week": day.week, "checklist": checklist, "date": prof.date_of(day),
        "prev": days[day.index - 1] if day.index else None,
        "next": days[day.index + 1] if day.index + 1 < len(days) else None,
        "is_today": day.index == prof.today_index(len(days)), "people": people, "me": people[0],
        "total_weeks": days[-1].week.number,
        "resources": _resources_for(day, me),
        "submissions": Submission.objects.filter(week=day.week).filter(visible_q(me, circle)).select_related("user").prefetch_related("comments"),
        "my_sub": Submission.objects.filter(week=day.week, user=me, day__isnull=True).first(),
        "branch": f"week-{day.week.number:02d}",
        "note_form": NoteForm(instance=Note.objects.filter(user=me, day=day).first()),
        "suggest_url": f"https://github.com/{settings.GITHUB_REPO}/issues/new?template=curriculum.yml&title={quote(title)}",
    })


@login_required
@require_POST
def tick(request, pk, item):
    day = get_object_or_404(Day, pk=pk)
    if item not in {k for k, _, _ in day.checklist(user=request.user)}:
        raise Http404
    obj = Tick.objects.filter(user=request.user, day=day, item=item)
    if obj.exists():
        obj.delete()
    else:
        Tick.objects.create(user=request.user, day=day, item=item)
    nxt = request.POST.get("next", "")
    return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else day.get_absolute_url())


@login_required
@require_POST
def add_task(request, pk):
    day = get_object_or_404(Day, pk=pk)
    form = TaskForm(request.POST)
    if form.is_valid():
        Task.objects.create(day=day, owner=request.user, text=form.cleaned_data["text"])
    return redirect(day)


@login_required
@require_POST
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    Tick.objects.filter(user=request.user, day=task.day, item=f"x{task.pk}").delete()
    task.delete()
    return redirect(task.day)


@login_required
@require_POST
def save_note(request, pk):
    day = get_object_or_404(Day, pk=pk)
    note = Note.objects.filter(user=request.user, day=day).first() or Note(user=request.user, day=day)
    form = NoteForm(request.POST, instance=note)
    if form.is_valid():
        form.save()
        messages.success(request, "Notes saved.")
    return redirect(day)


@login_required
def weeks(request):
    days = progress.all_days()
    people = progress.circle_stats(request.user, days)
    cur = days[people[0]["today_index"]] if days else None
    phases = []
    for w in Week.objects.all():
        wd = [d for d in days if d.week_id == w.pk]
        row = {"week": w, "current": cur and cur.week_id == w.pk,
               "start": people[0]["profile"].date_of(wd[0]) if wd else None,
               "people": [(p["user"], progress.week_percent(p, wd)) for p in people]}
        if phases and phases[-1]["name"] == w.phase:
            phases[-1]["weeks"].append(row)
        else:
            phases.append({"name": w.phase, "weeks": [row]})
    return render(request, "tracker/weeks.html", {"phases": phases, "total": len(days) // 7})


@login_required
def week_view(request, number):
    week = get_object_or_404(Week, number=number)
    days = progress.all_days()
    wd = [d for d in days if d.week_id == week.pk]
    people = progress.circle_stats(request.user, days)
    prof = people[0]["profile"]
    circle = [p["user"] for p in people]
    form = CheckInForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        c = form.save(commit=False)
        c.week, c.user = week, request.user
        c.save()
        messages.success(request, "Check-in posted.")
        return redirect(week)
    card = Scorecard.objects.filter(user=request.user, week=week).first()
    return render(request, "tracker/week.html", {
        "week": week, "users": circle, "last_week": Week.objects.count(),
        "rows": [{"day": d, "date": prof.date_of(d),
                  "people": [(p["user"], progress.level(p["fractions"][d.pk])) for p in people]} for d in wd],
        "people": [(p["user"], progress.week_percent(p, wd)) for p in people],
        "start": prof.date_of(wd[0]) if wd else None, "end": prof.date_of(wd[-1]) if wd else None,
        "resources": Resource.visible_to(request.user).filter(week=week, day__isnull=True),
        "submissions": Submission.objects.filter(week=week).filter(visible_q(request.user, circle)).select_related("user", "day"),
        "my_sub": Submission.objects.filter(week=week, user=request.user, day__isnull=True).first(),
        "branch": f"week-{week.number:02d}",
        "checkins": week.checkins.filter(visible_q(request.user, circle)).select_related("user")[:50],
        "checkin_form": form,
        "score_form": ScorecardForm(instance=card),
        "scorecards": week.scorecards.filter(user__in=circle).select_related("user"),
    })


@login_required
@require_POST
def delete_checkin(request, pk):
    c = get_object_or_404(CheckIn, pk=pk)
    if c.user != request.user and not request.user.is_staff:
        raise PermissionDenied
    c.delete()
    return redirect(c.week)


@login_required
@require_POST
def scorecard(request, number):
    week = get_object_or_404(Week, number=number)
    card = Scorecard.objects.filter(user=request.user, week=week).first() or Scorecard(user=request.user, week=week)
    form = ScorecardForm(request.POST, instance=card)
    if form.is_valid():
        form.save()
        messages.success(request, "Scorecard saved.")
    return redirect(week)


@login_required
def progress_view(request):
    return render(request, "tracker/progress.html", {"people": progress.circle_stats(request.user)})


# ---------- study group ----------

@login_required
def group(request):
    me = request.user
    prof = progress.profile_of(me)
    gform, jform = GroupForm(request.POST or None, prefix="g"), JoinForm(request.POST or None, prefix="j")
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create" and gform.is_valid() and not prof.group:
            prof.group = StudyGroup.objects.create(name=gform.cleaned_data["name"], code=StudyGroup.new_code(), created_by=me)
            prof.save()
            messages.success(request, "Group created. Share the invite link with up to 3 people.")
        elif action == "join" and jform.is_valid():
            return redirect("group_join", code=jform.cleaned_data["code"].strip())
        elif action == "leave" and prof.group:
            prof.group = None
            prof.save()
            messages.success(request, "You left the group.")
        return redirect("group")
    people = progress.circle_stats(me) if prof.group else []
    return render(request, "tracker/group.html", {
        "group": prof.group, "people": people, "gform": gform, "jform": jform,
        "invite": request.build_absolute_uri(f"/group/join/{prof.group.code}/") if prof.group else "",
        "to_review": Submission.objects.filter(user__in=[p["user"] for p in people], status="submitted").exclude(user=me)
        .select_related("user", "day") if people else [],
    })


@login_required
def group_join(request, code):
    g = StudyGroup.objects.filter(code=code).first()
    prof = progress.profile_of(request.user)
    if not g:
        messages.error(request, "That group code doesn't exist.")
    elif prof.group_id == g.pk:
        pass
    elif g.members.count() >= StudyGroup.MAX_MEMBERS:
        messages.error(request, f"{g.name} is full ({StudyGroup.MAX_MEMBERS} people).")
    elif request.method == "POST":
        prof.group = g
        prof.save()
        messages.success(request, f"You joined {g.name}.")
    else:
        return render(request, "tracker/group_join.html", {"g": g, "switching": prof.group})
    return redirect("group")


# ---------- hub: submissions and community ----------

@login_required
def hub(request):
    me = request.user
    circle = progress.circle(me)
    tab = request.GET.get("tab", "group")
    if tab == "all" and not me.is_staff:
        tab = "public"
    qs = Submission.objects.select_related("user", "week").prefetch_related("comments")
    if tab == "group":
        qs = qs.filter(user__in=circle)
    elif tab == "public":
        qs = qs.filter(visibility="public")
    week = request.GET.get("week", "")
    if week.isdigit():
        qs = qs.filter(week__number=int(week))
    since = timezone.now() - datetime.timedelta(days=7)
    active_ids = set(Tick.objects.filter(created__gte=since).values_list("user_id", flat=True))
    days = progress.all_days()
    shown = [progress.stats(u, days) for u in User.objects.filter(is_active=True, profile__show_in_community=True)
             .filter(pk__in=active_ids)[:30]]
    shown.sort(key=lambda s: (-s["streak"], -s["percent"]))
    return render(request, "tracker/hub.html", {
        "tab": tab, "week": week, "submissions": qs[:60], "weeks": Week.objects.all(),
        "stats": {"learners": User.objects.filter(is_active=True).count(), "active": len(active_ids),
                  "submissions": Submission.objects.filter(created__gte=since).count(),
                  "groups": StudyGroup.objects.count()},
        "learners": shown,
        "to_review": Submission.objects.filter(user__in=circle, status="submitted").exclude(user=me).count(),
    })


@login_required
def submission_view(request, pk):
    sub = get_object_or_404(Submission.objects.select_related("user", "day", "week"), pk=pk)
    me = request.user
    if not can_see(me, sub.user, sub.visibility):
        raise Http404
    reviewer = sub.user != me and (progress.same_group(me, sub.user) or me.is_staff)
    form = CommentForm(request.POST or None)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if reviewer and new_status in dict(Submission.STATUS):
            sub.status = new_status
            sub.save(update_fields=["status", "updated"])
        if form.is_valid():
            c = form.save(commit=False)
            c.submission, c.user = sub, me
            c.save()
        return redirect(sub)
    return render(request, "tracker/submission.html", {"sub": sub, "form": form, "statuses": Submission.STATUS,
                                                       "reviewer": reviewer})


# ---------- account ----------

@login_required
def account(request):
    me = request.user
    prof = progress.profile_of(me)
    pform = ProfileForm(request.POST or None, instance=prof, initial={"email": me.email})
    if request.method == "POST" and pform.is_valid():
        email = pform.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=me.pk).exists():
            pform.add_error("email", "Another account uses that email.")
        else:
            pform.save()
            me.email = email
            me.save(update_fields=["email"])
            messages.success(request, "Saved.")
            return redirect("account")
    return render(request, "tracker/account.html", {"pform": pform, "dform": DeleteAccountForm()})


@login_required
def export_data(request):
    me = request.user
    prof = progress.profile_of(me)
    data = {
        "username": me.username, "email": me.email, "joined": me.date_joined.isoformat(),
        "profile": {"start_date": prof.start_date.isoformat(), "github": prof.github, "group": str(prof.group or ""),
                    "email_updates": prof.email_updates, "show_in_community": prof.show_in_community},
        "ticks": [{"week": t.day.week.number, "day": t.day.position, "item": t.item, "at": t.created.isoformat()}
                  for t in me.ticks.select_related("day__week")],
        "tasks": [{"week": t.day.week.number, "day": t.day.position, "text": t.text} for t in me.tasks.select_related("day__week")],
        "notes": [{"week": n.day.week.number, "day": n.day.position, "text": n.text} for n in me.notes.select_related("day__week")],
        "resources": [{"name": r.name, "url": r.url, "week": r.week.number} for r in me.resources.select_related("week")],
        "submissions": [{"week": s.week.number if s.week else None, "title": s.title, "repo": s.repo, "branch": s.branch,
                         "link": s.link, "notes": s.notes, "status": s.status, "at": s.created.isoformat()}
                        for s in me.submissions.all()],
        "checkins": [{"week": c.week.number, "text": c.text, "link": c.link} for c in me.checkins.select_related("week")],
        "scorecards": [{"week": s.week.number, "shipped": s.shipped, "hours": str(s.hours)} for s in me.scorecards.select_related("week")],
    }
    resp = HttpResponse(json.dumps(data, indent=2), content_type="application/json")
    resp["Content-Disposition"] = 'attachment; filename="get-cracked-robotics-my-data.json"'
    return resp


@login_required
@require_POST
def delete_account(request):
    form = DeleteAccountForm(request.POST)
    if form.is_valid() and request.user.check_password(form.cleaned_data["password"]):
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, "Your account and all your data have been deleted.")
        return redirect("login")
    messages.error(request, "Wrong password. Nothing was deleted.")
    return redirect("account")


# ---------- create / edit / delete ----------

class Owned(LoginRequiredMixin):
    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if obj.user != self.request.user:
            raise PermissionDenied
        return obj


class StaffOnly(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


@login_required
def week_submit(request, number):
    """Submit (or update) this week's branch. One per learner per week; the link is worked out for them."""
    week = get_object_or_404(Week, number=number)
    me = request.user
    prof = progress.profile_of(me)
    sub = Submission.objects.filter(week=week, user=me, day__isnull=True).first()
    initial = {} if sub else {"branch": f"week-{week.number:02d}"}
    form = WeekSubmissionForm(request.POST or None, instance=sub, initial=initial, profile=prof)
    if request.method == "POST" and form.is_valid():
        if form.cleaned_data.get("github"):
            prof.github = form.cleaned_data["github"]
            prof.save(update_fields=["github"])
        s = form.save(commit=False)
        s.week, s.user, s.repo = week, me, prof.repo_url
        s.title = f"Week {week.number}: {week.fun_name or week.title}"
        s.link = s.branch_url
        if sub and sub.status == "changes":
            s.status = "submitted"  # pushed fixes: back in the review queue
        s.save()
        messages.success(request, "Branch submitted. Your group can review it now." if not sub else "Submission updated.")
        return redirect(s)
    return render(request, "tracker/week_submit.html", {
        "week": week, "form": form, "sub": sub, "repo_url": prof.repo_url,
        "branch": f"week-{week.number:02d}", "folder": Submission(week=week).folder,
    })


class SubmissionCreate(LoginRequiredMixin, CreateView):
    model = Submission
    form_class = SubmissionForm
    template_name = "tracker/form.html"

    def dispatch(self, request, *args, **kwargs):
        self.day = get_object_or_404(Day, pk=kwargs["day"])
        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        return {"title": self.day.title}

    def form_valid(self, form):
        form.instance.day, form.instance.week, form.instance.user = self.day, self.day.week, self.request.user
        messages.success(self.request, "Submitted. Your group can review it now.")
        return super().form_valid(form)

    def get_context_data(self, **kw):
        return super().get_context_data(heading=f"Submit work: {self.day.title}", back=self.day.get_absolute_url(),
                                        note="Push your work to GitHub first, then paste the pull request or commit link.", **kw)


class SubmissionUpdate(Owned, UpdateView):
    model = Submission
    form_class = SubmissionForm
    template_name = "tracker/form.html"

    def get(self, request, *a, **kw):
        obj = self.get_object()
        if obj.is_week_branch and obj.day_id is None:
            return redirect("week_submit", obj.week.number)
        return super().get(request, *a, **kw)

    def get_context_data(self, **kw):
        return super().get_context_data(heading="Edit submission", back=self.object.get_absolute_url(), **kw)


class SubmissionDelete(Owned, DeleteView):
    model = Submission
    template_name = "tracker/confirm_delete.html"

    def get_success_url(self):
        return (self.object.day or self.object.week).get_absolute_url()


class DayUpdate(StaffOnly, UpdateView):
    model = Day
    form_class = DayForm
    template_name = "tracker/form.html"

    def get_context_data(self, **kw):
        return super().get_context_data(heading=f"Edit official day: {self.object.title}", back=self.object.get_absolute_url(),
                                        note="This changes the curriculum for everyone. Run export_curriculum afterwards to save it to the repo.", **kw)


class WeekUpdate(StaffOnly, UpdateView):
    model = Week
    form_class = WeekForm
    template_name = "tracker/form.html"
    slug_field = slug_url_kwarg = "number"

    def get_context_data(self, **kw):
        return super().get_context_data(heading=f"Edit official week {self.object.number}", back=self.object.get_absolute_url(),
                                        note="This changes the curriculum for everyone.", **kw)


class ResourceCreate(LoginRequiredMixin, CreateView):
    model = Resource
    form_class = ResourceForm
    template_name = "tracker/form.html"

    def dispatch(self, request, *args, **kwargs):
        self.week = get_object_or_404(Week, number=kwargs["number"])
        self.day = get_object_or_404(Day, pk=request.GET["day"]) if request.GET.get("day") else None
        self.official = request.GET.get("official") == "1" and request.user.is_staff
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.week, form.instance.day = self.week, self.day
        form.instance.owner = None if self.official else self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return (self.day or self.week).get_absolute_url()

    def get_context_data(self, **kw):
        where = self.day.title if self.day else f"week {self.week.number}"
        kind = "an official" if self.official else "your own"
        return super().get_context_data(heading=f"Add {kind} resource to {where}", back=self.get_success_url(), **kw)


class ResourceMixin(LoginRequiredMixin):
    model = Resource

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if not obj.can_edit(self.request.user):
            raise PermissionDenied
        return obj

    def get_success_url(self):
        return (self.object.day or self.object.week).get_absolute_url()


class ResourceUpdate(ResourceMixin, UpdateView):
    form_class = ResourceForm
    template_name = "tracker/form.html"

    def get_context_data(self, **kw):
        return super().get_context_data(heading="Edit resource", back=self.get_success_url(), **kw)


class ResourceDelete(ResourceMixin, DeleteView):
    template_name = "tracker/confirm_delete.html"
