# Get Cracked Robotics

**A free, open 20-week path from programming foundations to job-ready robotics software engineering.**

Python → Linux and Git → C → C++ → maths → ROS 2 → simulation → control → state estimation → navigation → manipulation → computer vision → machine learning → reinforcement learning → a humanoid you build from scratch.

One task a day, about 3 hours, morning or night. Every week ends with something you can show.

- **Browse the curriculum:** [weeks/](weeks/)
- **Track your progress:** the dashboard (link coming soon). Sign up, pick your start date, tick off each day, submit your work, and see your streak and heatmap.
- **Learn with friends:** add each other as buddies to see each other's progress and review each other's submissions.

## How it works

| | |
| --- | --- |
| **20 weeks** | Foundations (1–5), robot software (6–10), manipulation (11–13), AI for robots (14–16), humanoid capstone (17–19), getting hired (20) |
| **7 days a week** | 4 study days (3 h), a project day (5 h), a review day (1 h), a checkpoint (3 h) |
| **Each day** | What to learn (with the best free resource), what to build, and a short extra task such as a LinkedIn post or interview practice |
| **Each week** | Core, reference and optional resources; what to spend time on, skim and skip; a paper to read from week 6; a clear "done when" |

## Start learning

1. **Fork this repo.** Your work goes in your fork, in each day's folder.
2. **Make an account on the dashboard** and set your start date.
3. Each day: open today's task, do it, push your code, tick it off, and submit the link.

You can also follow along with only the READMEs in [weeks/](weeks/). The dashboard just makes it easier to stay consistent.

## Improve the curriculum

Robotics moves fast, and the curriculum should keep up. Everything lives in one file: [`curriculum/curriculum.json`](curriculum/curriculum.json).

- **Spotted a dead link or a better course?** [Suggest a change](../../issues/new?template=curriculum.yml), or edit the JSON and open a pull request.
- **Want to personalise it for yourself?** Use the dashboard. Your own tasks, resources and notes only change your view.

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Run the dashboard yourself

```bash
cd dashboard
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_curriculum
python manage.py createsuperuser   # this account can edit the official curriculum
python manage.py runserver
```

Host it for free with Render and Neon: see [docs/DEPLOY.md](docs/DEPLOY.md).

## Repo layout

```
curriculum/curriculum.json   the whole plan, in one file you can edit
weeks/                       a README for every week and day (built from the JSON)
dashboard/                   Django app: accounts, progress, submissions, resources
docs/                        deploying, maintaining
```

## License

Code: [MIT](LICENSE). Curriculum content (`curriculum/` and `weeks/`): [CC BY 4.0](curriculum/LICENSE.md). Share it, adapt it, credit it.

Maintained by [@codejesse](https://github.com/codejesse) and contributors.
