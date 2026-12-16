# Maintaining the curriculum

`curriculum/curriculum.json` in the repo is the source of truth. The dashboard database is a copy of it, plus everyone's personal data.

## A pull request changes the curriculum

1. Review and merge it (CI checks the JSON loads and the READMEs match).
2. Render redeploys. The build runs `seed_curriculum`, which **adds** new weeks and days but doesn't overwrite existing ones.
3. To push edits to existing days, run once after deploy: `python manage.py seed_curriculum --update`. On Render's free plan there's no shell, so add `--update` to the `seed_curriculum` line in `dashboard/build.sh` for that one deploy, or run it locally against the production `DATABASE_URL`.

## You edit the curriculum in the dashboard

Maintainers see **Edit official day**, **Edit official week** and **Add official** buttons. Changes are live for everyone at once. To save them back to the repo, run locally against the production database:

```bash
cd dashboard
DATABASE_URL=... python manage.py export_curriculum --readmes
git commit -am "Curriculum: <what changed>" && git push
```

## Personal vs official

| | Who sees it | Who edits it |
| --- | --- | --- |
| Official days, weeks and resources | Everyone | Maintainers |
| My tasks, my resources, my notes | Only me | Me |
| Ticks, streaks, heatmap, scorecards, submissions | Me and my mutual buddies | Me (buddies can review submissions) |
