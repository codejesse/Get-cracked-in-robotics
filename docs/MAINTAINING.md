# Maintaining the curriculum

`curriculum/curriculum.json` in the repo is the source of truth. The dashboard database is a copy of it, plus everyone's personal data.

## A pull request changes the curriculum

1. Review and merge it (CI checks the JSON loads and the READMEs match).
2. CI passes and triggers the Render deploy. The build runs `seed_curriculum`, which **adds** new weeks and days but doesn't overwrite existing ones.
3. To push edits to existing days, run once after deploy: `python manage.py seed_curriculum --update`. Run it locally against the production `DATABASE_URL` (Render's free plan has no shell), or add `--update` to the `seed_curriculum` line in `dashboard/build.sh` for one deploy.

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
| Ticks, streaks, heatmap, scorecards | Me and my study group | Me |
| Submissions and check-ins | My group, or everyone if I choose | Me; my group reviews submissions |

## Maintainers

Maintainers are the usernames in the `MAINTAINERS` environment variable on Render. They're made staff and superusers on every deploy. Remove a name and redeploy to revoke edit rights (then untick "staff" in the admin).

## Moderation

Maintainers see every submission (Hub → "All") and can delete check-ins or deactivate accounts in the admin. Act on reports under the [Code of Conduct](../CODE_OF_CONDUCT.md).
