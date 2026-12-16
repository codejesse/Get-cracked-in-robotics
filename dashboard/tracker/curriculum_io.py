"""Read and write curriculum/curriculum.json, and render the repo's week/day READMEs."""
import json
import re

from django.conf import settings
from django.db import transaction

from .models import Day, Resource, Week

WEEK_FIELDS = ["title", "fun_name", "short", "phase", "why", "done_when", "outcomes", "spend", "skim", "skip"]
DAY_FIELDS = ["title", "kind", "hours", "learn", "do", "plus", "folder"]


def slug(s, n=48):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().replace("++", "pp")).strip("-")
    return s[:n].rstrip("-")


def default_day_readme(folder):
    return (f"## Where your work goes\n\nFork the repo and work in `{folder}/`.\n"
            "Commit on a branch, open a pull request in your fork, then submit the link here.\n\n"
            "## Tips\n\nNothing yet. Found a better explanation or a gotcha? Suggest it.")


def default_week_readme(w):
    return f"## Week project\n\n{w.get('project', '')}\n\n## Done when\n\n**{w.get('done_when', '')}**\n"


def load(path=None):
    return json.loads((path or settings.CURRICULUM_PATH).read_text())


@transaction.atomic
def import_curriculum(data, update=False):
    """Create missing weeks/days/official resources. With update=True, also overwrite official content."""
    R = data["resources"]
    made = changed = 0
    for w in data["weeks"]:
        fields = {f: w.get(f, "") for f in WEEK_FIELDS}
        fields.update(paper_title=w.get("paper", {}).get("title", ""), paper_url=w.get("paper", {}).get("url", ""),
                      readme=w.get("readme") or default_week_readme(w))
        week, created = Week.objects.get_or_create(number=w["number"], defaults=fields)
        made += created
        if update and not created:
            for k, v in fields.items():
                setattr(week, k, v)
            week.save()
            changed += 1
        if created or update:
            wanted = [(k, kind) for kind in ("core", "reference", "optional") for k in w["resources"].get(kind, [])]
            existing = {r.key: r for r in week.resources.filter(owner__isnull=True, day__isnull=True)}
            for key, kind in wanted:
                r = existing.pop(key, None) or Resource(week=week, key=key)
                r.name, r.url, r.kind = R[key]["name"], R[key].get("url", ""), kind
                r.save()
            if update:
                for r in existing.values():
                    r.delete()
        for d in w["days"]:
            dfields = {f: d.get(f, "") for f in DAY_FIELDS}
            dfields["hours"] = d.get("hours", 3)
            dfields["readme"] = d.get("readme") or default_day_readme(d.get("folder", ""))
            day, dcreated = Day.objects.get_or_create(week=week, position=d["position"], defaults=dfields)
            made += dcreated
            if update and not dcreated:
                for k, v in dfields.items():
                    setattr(day, k, v)
                day.save()
    return made, changed


def export_curriculum():
    """The official curriculum as a dict in the file's format."""
    resources, weeks = {}, []
    for week in Week.objects.prefetch_related("days", "resources"):
        lists = {"core": [], "reference": [], "optional": []}
        for r in week.resources.all():
            if r.owner_id or r.day_id:
                continue
            key = r.key or slug(r.name, 30)
            resources[key] = {"name": r.name, "url": r.url}
            lists[r.kind].append(key)
        w = {f: getattr(week, f) for f in WEEK_FIELDS}
        w = {"number": week.number, **w, "paper": {"title": week.paper_title, "url": week.paper_url}, "resources": lists}
        days = []
        for d in week.days.order_by("position"):
            dd = {"position": d.position, **{f: getattr(d, f) for f in DAY_FIELDS}}
            if d.readme.strip() != default_day_readme(d.folder).strip():
                dd["readme"] = d.readme
            days.append(dd)
        w["days"] = days
        project = next((d.do for d in week.days.all() if d.kind == "project"), "")
        w["project"] = project
        if week.readme.strip() != default_week_readme(w).strip():
            w["readme"] = week.readme
        weeks.append(w)
    data = load()
    data["resources"], data["weeks"] = resources, weeks
    return data


def render_readmes(data, root):
    """Write weeks/<week>/README.md and weeks/<week>/<day>/README.md. Returns number of files written."""
    R = data["resources"]
    n = 0
    for w in data["weeks"]:
        wdir = root / f"weeks/w{w['number']:02d}-{slug(w['title'])}"
        wdir.mkdir(parents=True, exist_ok=True)
        rows = "\n".join(f"| {d['position']} | [{d['title']}]({d['folder'].split('/')[-1]}/) | {d['hours']} h |" for d in w["days"])
        def res(kind, w=w):
            return "\n".join(f"- [{R[k]['name']}]({R[k]['url']})" for k in w["resources"].get(kind, [])) or "- none"
        p = w.get("paper", {})
        paper = f"[{p['title']}]({p['url']})" if p.get("url") else (p.get("title") or "Papers start in week 6.")
        (wdir / "README.md").write_text(f"""# Week {w['number']}: {w['title']}

*{w['fun_name']}* · {w['phase']}

{w['why']}

**Done when:** {w['done_when']}

## Days

| Day | Task | Time |
| --- | --- | --- |
{rows}

## Resources

**Core: do these**
{res('core')}

**Reference: read the chapter a task names**
{res('reference')}

**Optional: only if you're ahead**
{res('optional')}

**Paper of the week:** {paper}

## Spend, skim, skip

- **Spend time on:** {w['spend']}
- **Skim:** {w['skim']}
- **Skip:** {w['skip']}

## You'll be able to

{w['outcomes']}
""")
        n += 1
        for d in w["days"]:
            ddir = root / d["folder"]
            ddir.mkdir(parents=True, exist_ok=True)
            plus = f"\n## Plus\n\n{d['plus']}\n" if d.get("plus") else ""
            (ddir / "README.md").write_text(f"""# {d['title']}

Week {w['number']} · Day {d['position']} · {d['hours']} hours

## Learn

{d['learn']}

## Do

{d['do']}
{plus}
## Your work

Fork this repo and put your code and notes in this folder. Track your progress on the dashboard.
""")
            n += 1
    index = "\n".join(
        f"| [{w['number']}](w{w['number']:02d}-{slug(w['title'])}/) | {w['phase']} | {w['title']} | {w['done_when']} |"
        for w in data["weeks"])
    (root / "weeks/README.md").write_text(
        "# The curriculum\n\n"
        f"{len(data['weeks'])} weeks, 7 days each: four study days, a project day, a review day and a checkpoint.\n"
        "Study days are about 3 hours, project days 5. Edit `curriculum/curriculum.json` to change anything.\n\n"
        "| Week | Phase | Topic | Done when |\n| --- | --- | --- | --- |\n" + index + "\n")
    return n + 1
