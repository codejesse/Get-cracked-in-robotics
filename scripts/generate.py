#!/usr/bin/env python3
"""Generate week folders and the dashboard bundle from curriculum/curriculum.json.

Run from the repo root:  python3 scripts/generate.py

- Creates weeks/wNN-<topic>/dN-<day>-<task>/ folders with a README for every day.
- README files that start with the GENERATED marker are refreshed from the curriculum;
  anything else you write (code, notes, your own folders) is never touched.
- Builds dashboard/dist/worker.js (the Cloudflare Worker that serves the dashboard).
"""
import json, re, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "curriculum/curriculum.json").read_text())
R, WEEKS = C["R"], C["W"]
START = datetime.date.fromisoformat(C["start"])
MARK = "<!-- GENERATED from curriculum/curriculum.json: edits here are overwritten. Put your work in your own folder. -->"
DOW = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def slug(s, n=48):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().replace("++", "pp")).strip("-")
    return s[:n].rstrip("-")


def week_dir(w):
    return f"weeks/w{w['n']:02d}-{slug(w['t'])}"


def day_list(w):
    """The 7 days of a week, in plan order (Tue..Mon)."""
    out = []
    for p in range(7):
        d = START + datetime.timedelta(days=(w["n"] - 1) * 7 + p)
        if p < 4:
            title, learn, do, kind, hrs = *w["days"][p], "day", 3
        elif p == 4:
            title, learn, do, kind, hrs = w["sat"][0], "Your notes from this week", w["sat"][1], "project", 5
        elif p == 5:
            title, learn, do, kind, hrs = "Weekly review and scorecard", "Everyone's scorecards on the dashboard", "Fill in your scorecard, plan next week, draft Tuesday's LinkedIn post.", "review", 1
        else:
            title, learn, do, kind, hrs = *w["mon"], "day", 3
        folder = f"d{p + 1}-{DOW[d.weekday()]}-{slug(title, 40)}"
        out.append(dict(p=p, date=d, title=title, learn=learn, do=do, kind=kind, hrs=hrs, folder=folder))
    return out


def res_lines(keys, star=False):
    return "\n".join(f"- {'⭐ ' if star else ''}[{R[k][0]}]({R[k][1]})" for k in keys)


def when(kind):
    return {"project": "Day 10:00–15:00 **or** night 20:00–01:00 (5 h)",
            "review": "Any time (1 h)"}.get(kind, "Morning 09:30–12:30 **or** night 22:00–01:00 (3 h: learn 1 h, do 1.5 h, plus 30 min)")


def write_generated(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not path.read_text().startswith(MARK):
        return False
    path.write_text(MARK + "\n\n" + text)
    return True


def week_readme(w, days):
    paper = w.get("paper")
    p = (f"[{paper[0]}]({paper[1]})" if paper and paper[1] else (paper[0] + " (search Google Scholar)" if paper else "Papers start in Week 6."))
    rows = "\n".join(f"| {d['date']:%a %d %b} | [{d['title']}]({d['folder']}/) | {d['hrs']} h |" for d in days)
    return f"""# Week {w['n']} · {w['t']}

*{w['fun']}* · Phase: **{w['phase']}** · {days[0]['date']:%d %b} – {days[-1]['date']:%d %b %Y}

{w['why']}

## Days

| Date | Task | Clock |
| --- | --- | --- |
{rows}

## Resources

**Core (do these)**
{res_lines(w['core'], True)}

**Reference (read the chapter a task names)**
{res_lines(w['ref']) or '- none'}

**Optional (only if you're ahead)**
{res_lines(w['opt']) or '- none'}

**Paper of the week (Wednesday):** {p}

## Spend, skim, skip

- **Spend:** {w['spend']}
- **Skim:** {w['skim']}
- **Skip:** {w['skip']}

## You'll be able to

{w['out']}

## Done when

**{w['done']}**
"""


def day_readme(w, d):
    plus = []
    dow = d["date"].weekday()
    if dow == 1: plus.append("LinkedIn post: what we built last week" if w["n"] > 1 else "LinkedIn kick-off post")
    if dow == 4: plus.append("LinkedIn post: one thing we learned this week")
    if dow == 3 and w["n"] >= 5: plus.append("Send 2 job applications")
    if dow in (0, 2) and w["n"] >= 3: plus.append("NeetCode: 2 problems")
    extra = ""
    if d["kind"] == "review":
        extra = """
## Scorecard (also fill it in on the dashboard)

- Shipped the week's Done? yes / no
- Paper or reading note? yes / no
- LinkedIn posts:
- Applications sent:
- Hours clocked:
- One thing that slowed me down:
"""
    return f"""# {d['title']}

Week {w['n']} · {w['t']} · *{w['fun']}* · **{d['date']:%A %d %B %Y}**

**When:** {when(d['kind'])}

## Learn
{d['learn']}

Core: {", ".join(f"[{R[k][0]}]({R[k][1]})" for k in w['core'])}

## Do
{d['do']}
{"" if not plus else chr(10) + "## Plus" + chr(10) + chr(10).join("- " + x for x in plus) + chr(10)}{extra}
## Where your work goes

Make a folder with your name in here (for example `jesse/`) and put your code and notes in it.
Commit on a branch named `w{w['n']:02d}-d{d['p'] + 1}-<your-name>` and open a pull request for your buddy to review.

- [ ] Learn
- [ ] Do
- [ ] Notes (3 lines: what I learned, what broke, what's next)
- [ ] Ticked on the dashboard
"""


def main():
    made = 0
    index = ["| Week | Dates | Topic | Fun name | Done when |", "| --- | --- | --- | --- | --- |"]
    for w in WEEKS:
        days = day_list(w)
        wd = ROOT / week_dir(w)
        made += write_generated(wd / "README.md", week_readme(w, days))
        for d in days:
            made += write_generated(wd / d["folder"] / "README.md", day_readme(w, d))
        if w.get("paper"):
            made += write_generated(wd / "papers/README.md", f"# Paper notes · Week {w['n']}\n\nPaper: {w['paper'][0]}\n\nOne file per person: `papers/<your-name>.md` with the problem, key equation, assumptions, what you implemented and what the paper glosses over.\n")
        index.append(f"| [{w['n']}]({week_dir(w)}/) | {days[0]['date']:%d %b} – {days[-1]['date']:%d %b} | {w['t']} | {w['fun']} | {w['done']} |")
    write_generated(ROOT / "CURRICULUM.md", "# Curriculum\n\n20 weeks, foundations to hired. Source of truth: `curriculum/curriculum.json`.\n\n" + "\n".join(index) + "\n")
    # dashboard bundle
    src = ROOT / "dashboard/src"
    html = (src / "app.html").read_text()
    html = html.replace("__APP_JS__", (src / "app.js").read_text())
    html = html.replace("__CUR__", json.dumps(C, ensure_ascii=False).replace("<", "\\u003c"))
    worker = (src / "worker.js").read_text().replace("__HTML__", json.dumps(html))
    (ROOT / "dashboard/dist").mkdir(exist_ok=True)
    (ROOT / "dashboard/dist/worker.js").write_text(worker)
    print(f"Wrote {made} generated READMEs and dashboard/dist/worker.js ({len(worker) // 1024} KB)")


if __name__ == "__main__":
    main()
