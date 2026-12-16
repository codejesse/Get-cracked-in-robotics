# Get Cracked Robotics

A 20-week plan to go from Python foundations to a job-ready robotics software engineer: Python, Linux, C, C++, maths, ROS 2, simulation, control, state estimation, navigation, manipulation, vision, ML, RL, and a humanoid capstone. One task a day, about 3 hours, done in the morning or at night.

**Dashboard:** `https://get-cracked-robotics.<your-subdomain>.workers.dev` (see [Deploy the dashboard](#deploy-the-dashboard))

## How it's organised

```
curriculum/curriculum.json   the whole plan: weeks, days, resources, papers (single source of truth)
weeks/
  w01-python-fundamentals/
    README.md                week goal, resources (core / reference / optional), spend-skim-skip, done-when
    d1-tue-python-setup-and-first-programs/
      README.md              that day's learn / do / plus, time options, checklist
      jesse/                 your work goes in a folder with your name
    ...
    d5-sat-project-...       the week's project
    d6-sun-weekly-review-... scorecard
    d7-mon-...               checkpoint
    papers/                  paper notes (from week 6)
  ...
  w20-portfolio-interviews-and-launch/
dashboard/                   Cloudflare Worker + D1 dashboard (progress, heatmaps, streaks, edits)
scripts/generate.py          rebuilds week READMEs and the dashboard from the curriculum
CURRICULUM.md                one-page index of all 20 weeks
```

## Daily workflow

1. Open the dashboard. It shows today's task and how long to clock (morning 09:30–12:30 or night 22:00–01:00).
2. Open the day's folder (the dashboard links straight to it).
3. Make a branch: `git switch -c w01-d1-<your-name>`.
4. Work inside `weeks/<week>/<day>/<your-name>/`. Add a 3-line `notes.md`: what you learned, what broke, what's next.
5. Push, open a pull request, and ask your buddy to review it.
6. Tick the day on the dashboard and paste the PR or commit link as proof.

Sunday: fill in the scorecard on the dashboard. Tuesday and Friday: LinkedIn post.

## Changing the plan

- **Small changes** (swap a tutorial for one day, add a task, add a resource): use **Edit** on the dashboard. Everyone sees it straight away.
- **Permanent changes** (new week, different course, reorder): edit `curriculum/curriculum.json`, then run:

  ```bash
  python3 scripts/generate.py
  ```

  This refreshes the generated READMEs (files starting with the GENERATED marker) and rebuilds the dashboard. Your own files are never touched. Commit, push, and redeploy the dashboard.

## Deploy the dashboard

Free on Cloudflare (Workers + D1). In `dashboard/`:

```bash
npx wrangler login
npx wrangler d1 create gcr-db            # paste the database_id into dashboard/wrangler.toml
npx wrangler deploy
```

The first person to open the URL sets it up. Use **Invite** to copy the join link for everyone else.
Optional: add `CLOUDFLARE_API_TOKEN` as a GitHub Actions secret and every push to `main` redeploys the dashboard.

## Rules we hold ourselves to

- No zero days: on a bad day, 25 minutes and one commit.
- The core algorithm each week is written by hand. AI tools are fine for boilerplate and debugging.
- Every week ships something you can show: a plot, a number or a video.
- One core course per topic. No tutorial-hopping.
