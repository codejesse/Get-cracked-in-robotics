# Get Cracked Robotics

[![CI/CD](https://github.com/codejesse/Get-cracked-in-robotics/actions/workflows/ci.yml/badge.svg)](https://github.com/codejesse/Get-cracked-in-robotics/actions/workflows/ci.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Curriculum: CC BY 4.0](https://img.shields.io/badge/curriculum-CC%20BY%204.0-green)](curriculum/LICENSE.md)

**A free, open 22-week path from programming foundations to job-ready robotics software engineer, learned in small study groups.**

Python → Linux and Git → C → C++ → maths → ROS 2 → simulation → control → state estimation → navigation → **testing, CI/CD and deployment** → manipulation → computer vision → machine learning → reinforcement learning → **robot cybersecurity** → a humanoid you build from scratch → getting hired.

One task a day, about 3 hours, morning or night. Every week ends with something you can show.

**Dashboard:** *(link coming soon)*: sign up, pick your start date, tick off each day, submit your pull requests, and keep each other accountable in a study group of up to 4.

## How it works

| | |
| --- | --- |
| **22 weeks** | Foundations (1–5) · Robot software (6–11) · Manipulation (12–14) · AI for robots (15–17) · Robot security (18) · Humanoid capstone (19–21) · Getting hired (22) |
| **Each day** | What to learn (best free resource first), what to build, and a short extra (LinkedIn post, interview practice) |
| **Each week** | Core / reference / optional resources, what to spend time on, skim and skip, a paper from week 6, a clear "done when", and a check-in thread |
| **Study groups** | Up to 4 people see each other's streaks and heatmaps and review each other's submissions |
| **Submissions** | One branch per week (`week-03`). Push it, submit it once, and your group reviews it: approve, or ask for changes. Share to the community Hub if you want |

Browse the whole plan without an account: [weeks/](weeks/).

## Start learning

1. **Fork this repo** and clone your fork. Sign up on the dashboard and start or join a study group.
2. **Each week, one branch:**
   ```bash
   ./scripts/week.sh 3                      # creates week-03 from the latest curriculum
   # work in weeks/w03-…/d1-…, d2-…, …
   git add -A && git commit -m "w03 d2: linked list with tests"
   git push -u origin week-03
   ```
3. **Submit the branch once** from the week page. Your group reviews every push to it, and you tick off each day as you go.

Turn on Actions in your fork and every push to a `week-*` branch runs your tests. The dashboard's **How to submit** page has the details.

## Improve the curriculum

Robotics moves fast. The whole plan is one file: [`curriculum/curriculum.json`](curriculum/curriculum.json).

- Dead link or a better free course? [Suggest a change](../../issues/new?template=curriculum.yml), or edit the JSON and open a PR.
- Want something extra just for you? Add your own tasks, resources and notes in the dashboard; only you see them.

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Run it

```bash
# quickest: production-like, with Postgres
docker compose up --build              # http://localhost:8000

# or plain Python
cd dashboard && python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py migrate && python manage.py createcachetable && python manage.py seed_curriculum
python manage.py createsuperuser       # can edit the official curriculum
python manage.py runserver
```

- [Architecture](docs/ARCHITECTURE.md): system, data model, permissions, security
- [Go live](docs/DEPLOY.md): Render + Neon, CI/CD, hardening checklist
- [Maintaining](docs/MAINTAINING.md): how curriculum changes flow

## Your own copy

Fork it, set your own `DATABASE_URL`, and deploy: your learners' data then stays with you. If you publish a copy, credit **Get Cracked Robotics** with a link back here and note what you changed (required by the CC BY 4.0 curriculum licence).

## License

Code: [MIT](LICENSE) · Curriculum (`curriculum/`, `weeks/`): [CC BY 4.0](curriculum/LICENSE.md) · [Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Code of Conduct](CODE_OF_CONDUCT.md)

Maintained by [@codejesse](https://github.com/codejesse) and contributors.
