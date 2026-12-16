from urllib.parse import quote

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, UpdateView

from . import progress
from .forms import (BuddyForm, CommentForm, DayForm, NoteForm, ProfileForm, ResourceForm, ScorecardForm,
                    SignupForm, SubmissionForm, TaskForm, WeekForm)
from .models import Buddy, Day, Note, Resource, Scorecard, Submission, Task, Tick, Week


def signup(request):
    if request.user.is_authenticated:
        return redirect("today")
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        prof = progress.profile_of(user)
        prof.start_date = form.cleaned_data["start_date"]
        prof.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}. Here's your Day 1.")
        return redirect("today")
    return render(request, "registration/signup.html", {"form": form})


def can_see(viewer, owner):
    return viewer == owner or viewer.is_staff or owner.pk in Buddy.mutual_ids(viewer)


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
    note = Note.objects.filter(user=me, day=day).first()
    title = f"Suggestion for week {day.week.number}, day {day.position}: {day.title}"
    return render(request, "tracker/day.html", {
        "day": day, "week": day.week, "checklist": checklist, "date": prof.date_of(day),
        "prev": days[day.index - 1] if day.index else None,
        "next": days[day.index + 1] if day.index + 1 < len(days) else None,
        "is_today": day.index == prof.today_index(len(days)), "people": people,
        "resources": _resources_for(day, me),
        "submissions": day.submissions.filter(user__in=circle).select_related("user").prefetch_related("comments"),
        "note_form": NoteForm(instance=note),
        "suggest_url": f"https://github.com/{_repo()}/issues/new?template=curriculum.yml&title={quote(title)}",
    })


def _repo():
    from django.conf import settings
    return settings.GITHUB_REPO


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
    return redirect(request.POST.get("next") or day.get_absolute_url())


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
        row = {"week": w, "current": cur and cur.week_id == w.pk, "start": people[0]["profile"].date_of(wd[0]) if wd else None,
               "people": [(p["user"], progress.week_percent(p, wd)) for p in people]}
        if phases and phases[-1]["name"] == w.phase:
            phases[-1]["weeks"].append(row)
        else:
            phases.append({"name": w.phase, "weeks": [row]})
    return render(request, "tracker/weeks.html", {"phases": phases})


@login_required
def week_view(request, number):
    week = get_object_or_404(Week, number=number)
    days = progress.all_days()
    wd = [d for d in days if d.week_id == week.pk]
    people = progress.circle_stats(request.user, days)
    prof = people[0]["profile"]
    rows = [{"day": d, "date": prof.date_of(d),
             "people": [(p["user"], progress.level(p["fractions"][d.pk])) for p in people]} for d in wd]
    circle = [p["user"] for p in people]
    card = Scorecard.objects.filter(user=request.user, week=week).first()
    return render(request, "tracker/week.html", {
        "week": week, "rows": rows, "users": circle, "last_week": Week.objects.count(),
        "people": [(p["user"], progress.week_percent(p, wd)) for p in people],
        "start": prof.date_of(wd[0]) if wd else None, "end": prof.date_of(wd[-1]) if wd else None,
        "resources": Resource.visible_to(request.user).filter(week=week, day__isnull=True),
        "submissions": Submission.objects.filter(day__week=week, user__in=circle).select_related("user", "day"),
        "score_form": ScorecardForm(instance=card),
        "scorecards": week.scorecards.filter(user__in=circle).select_related("user"),
    })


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


@login_required
def account(request):
    me = request.user
    prof = progress.profile_of(me)
    pform = ProfileForm(request.POST if request.POST.get("form") == "profile" else None, instance=prof)
    bform = BuddyForm(request.POST if request.POST.get("form") == "buddy" else None)
    if request.method == "POST":
        if request.POST.get("form") == "profile" and pform.is_valid():
            pform.save()
            messages.success(request, "Saved.")
            return redirect("account")
        if request.POST.get("form") == "buddy" and bform.is_valid():
            other = bform.cleaned_data["username"]
            if other != me:
                Buddy.objects.get_or_create(from_user=me, to_user=other)
                messages.success(request, f"Request sent to {other.username}. You'll see each other once they add you back.")
            return redirect("account")
        if request.POST.get("remove"):
            Buddy.objects.filter(from_user=me, to_user_id=request.POST["remove"]).delete()
            return redirect("account")
    out = set(Buddy.objects.filter(from_user=me).values_list("to_user_id", flat=True))
    inc = Buddy.objects.filter(to_user=me).select_related("from_user")
    sent = Buddy.objects.filter(from_user=me).select_related("to_user")
    return render(request, "tracker/account.html", {
        "pform": pform, "bform": bform,
        "mutual": [b.to_user for b in sent if b.to_user_id in {i.from_user_id for i in inc}],
        "pending_out": [b.to_user for b in sent if b.to_user_id not in {i.from_user_id for i in inc}],
        "pending_in": [b.from_user for b in inc if b.from_user_id not in out],
    })


@login_required
def submissions(request):
    circle = progress.circle(request.user)
    qs = Submission.objects.filter(user__in=circle).select_related("user", "day", "day__week").prefetch_related("comments")
    who, status = request.GET.get("who", ""), request.GET.get("status", "")
    if who:
        qs = qs.filter(user__username=who)
    if status:
        qs = qs.filter(status=status)
    return render(request, "tracker/submissions.html", {
        "submissions": qs, "users": circle, "who": who, "status": status, "statuses": Submission.STATUS,
        "to_review": Submission.objects.filter(user__in=circle, status="submitted").exclude(user=request.user).count(),
    })


@login_required
def submission_view(request, pk):
    sub = get_object_or_404(Submission.objects.select_related("user", "day"), pk=pk)
    if not can_see(request.user, sub.user):
        raise Http404
    form = CommentForm(request.POST or None)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in dict(Submission.STATUS) and sub.user != request.user:
            sub.status = new_status
            sub.save(update_fields=["status", "updated"])
        if form.is_valid():
            c = form.save(commit=False)
            c.submission, c.user = sub, request.user
            c.save()
        return redirect(sub)
    return render(request, "tracker/submission.html", {"sub": sub, "form": form, "statuses": Submission.STATUS})


# ---- create / edit / delete ----

class Owned(LoginRequiredMixin):
    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if obj.user != self.request.user:
            raise PermissionDenied
        return obj


class StaffOnly(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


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
        form.instance.day, form.instance.user = self.day, self.request.user
        messages.success(self.request, "Submitted. Your buddies can now review it.")
        return super().form_valid(form)

    def get_context_data(self, **kw):
        return super().get_context_data(heading=f"Submit work: {self.day.title}", back=self.day.get_absolute_url(), **kw)


class SubmissionUpdate(Owned, UpdateView):
    model = Submission
    form_class = SubmissionForm
    template_name = "tracker/form.html"

    def get_context_data(self, **kw):
        return super().get_context_data(heading="Edit submission", back=self.object.get_absolute_url(), **kw)


class SubmissionDelete(Owned, DeleteView):
    model = Submission
    template_name = "tracker/confirm_delete.html"

    def get_success_url(self):
        return self.object.day.get_absolute_url()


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
