# Contributing

> **Learners:** your `week-NN` branches stay in your fork. Please don't open pull requests with your weekly work here; submit them on the dashboard instead.

Thanks for helping. There are two kinds of contribution.

## 1. The curriculum

The whole plan is in [`curriculum/curriculum.json`](curriculum/curriculum.json).

**Good changes:** a dead link fixed; a clearer or more current free resource; a task that's too vague made specific; a missing foundation added; a fix to a wrong fact or date.

**Please don't:** add paid courses as core resources; add a resource you haven't used; add several alternatives for the same thing (one core course per topic is the rule).

How:

1. Small idea? [Open a curriculum suggestion](../../issues/new?template=curriculum.yml).
2. Ready to edit? Change `curriculum/curriculum.json`, then rebuild the READMEs:
   ```bash
   cd dashboard && python manage.py render_readmes
   ```
3. Open a pull request saying why the change is better. CI checks that the JSON loads and the READMEs match.

Each day has `title`, `kind` (`day`, `project`, `review`), `hours`, `learn`, `do`, `plus` and `folder`.
Each week lists resources by key under `core`, `reference` and `optional`; the keys are defined once in `resources` at the top.

## 2. The dashboard (Django)

```bash
cd dashboard
pip install -r requirements-dev.txt
python manage.py migrate && python manage.py createcachetable && python manage.py seed_curriculum
ruff check . && python manage.py test tracker
python manage.py runserver
```

- Keep it simple: server-rendered Django templates, one CSS file, no build step.
- Add a test for anything involving permissions or progress maths.
- Learners' data is private by default: only their study group (or everyone, if they choose) sees it. Keep it that way, and add a test for any new visibility rule.
- Read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) first.

## Pull requests

Small and focused, with a clear title. Be kind in reviews. See the [Code of Conduct](CODE_OF_CONDUCT.md).
