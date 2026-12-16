"""Progress maths per learner: levels per day, streaks, heatmap. Each learner has their own start date."""
from .models import Day, Profile, Task, Tick


def profile_of(user):
    return Profile.objects.get_or_create(user=user)[0]


def all_days():
    return list(Day.objects.select_related("week").order_by("week__number", "position"))


def current_day(user, days=None):
    days = days or all_days()
    return days[profile_of(user).today_index(len(days))] if days else None


def _user_data(user):
    ticks = set(Tick.objects.filter(user=user).values_list("day_id", "item"))
    tasks = {}
    for t in Task.objects.filter(owner=user):
        tasks.setdefault(t.day_id, []).append(t)
    return ticks, tasks


def level(fraction):
    if fraction <= 0:
        return 0
    if fraction >= 1:
        return 4
    return max(1, min(3, round(fraction * 4)))


def stats(user, days):
    prof = profile_of(user)
    ticks, tasks = _user_data(user)
    ti = prof.today_index(len(days))
    fr, counts = {}, {}
    for d in days:
        keys = [k for k, _, _ in d.checklist(tasks=tasks.get(d.pk, []))]
        counts[d.pk] = len(keys)
        fr[d.pk] = (sum((d.pk, k) in ticks for k in keys) / len(keys)) if keys else 0
    done = [fr[d.pk] >= 1 for d in days]
    streak, i = 0, ti
    if i >= 0 and not done[i]:
        i -= 1
    while i >= 0 and done[i]:
        streak, i = streak + 1, i - 1
    longest = run = 0
    for k in range(ti + 1):
        run = run + 1 if done[k] else 0
        longest = max(longest, run)
    total = sum(counts.values()) or 1
    ticked = sum(round(fr[d.pk] * counts[d.pk]) for d in days)
    nweeks = max(d.week.number for d in days)
    grid = [[None] * nweeks for _ in range(7)]
    for d in days:
        grid[d.position - 1][d.week.number - 1] = {
            "day": d, "level": level(fr[d.pk]), "future": d.index > ti, "today": d.index == ti,
            "date": prof.date_of(d)}
    return {"user": user, "profile": prof, "streak": streak, "longest": longest, "days_done": sum(done),
            "hours": round(sum(d.hours * fr[d.pk] for d in days)), "percent": round(ticked / total * 100),
            "today_index": ti, "week_now": ti // 7 + 1, "today_level": level(fr[days[ti].pk]), "grid": grid, "fractions": fr,
            "weeks": nweeks}


def circle(user):
    """You first, then the rest of your study group."""
    group = profile_of(user).group
    if not group:
        return [user]
    return [user] + [u for u in group.members if u.pk != user.pk]


def same_group(a, b):
    ga, gb = profile_of(a).group_id, profile_of(b).group_id
    return ga is not None and ga == gb


def circle_stats(user, days=None):
    days = days or all_days()
    return [stats(u, days) for u in circle(user)]


def week_percent(st, week_days):
    vals = [st["fractions"][d.pk] for d in week_days]
    return round(sum(vals) / len(vals) * 100) if vals else 0
