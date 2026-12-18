# Architecture

Get Cracked Robotics is deliberately boring tech: one Django app, server-rendered HTML, one Postgres database. No JavaScript build step, no separate API, no microservices. That keeps it cheap to host, easy for contributors to read, and hard to break.

## System

```mermaid
flowchart LR
  subgraph Learners
    B[Browser]
    F[Learner's fork on GitHub<br/>code, PRs, CI]
  end
  subgraph GitHub["GitHub: codejesse/Get-cracked-in-robotics"]
    R[curriculum/curriculum.json<br/>weeks/ READMEs<br/>dashboard/ code]
    A[GitHub Actions<br/>lint · tests on Postgres · audit<br/>build image · deploy]
    G[(GHCR<br/>Docker image)]
  end
  subgraph Render["Render (web service)"]
    W[gunicorn + Django<br/>WhiteNoise static files]
  end
  N[(Neon Postgres)]

  B -- HTTPS --> W
  W -- SQL over TLS --> N
  R -- push / PR --> A
  A -- image --> G
  A -- deploy hook, only if tests pass --> W
  W -. seed_curriculum on deploy .-> R
  F -- week branch submitted (week-NN) --> B
```

- **Render** runs the app (gunicorn, 2 workers). Health check: `GET /healthz` checks the database.
- **Neon** holds all data. Point-in-time restore covers backups.
- **GitHub Actions** is the only path to production: lint, tests against real Postgres, dependency audit and Django's deploy checks must pass before the image is built and the deploy hook fires.
- **The same Docker image** runs anywhere else (Fly.io, a VPS, `docker compose up` locally).

## Inside the app

```mermaid
flowchart TB
  U[urls.py] --> V[views.py<br/>pages and forms]
  V --> P[progress.py<br/>streaks · heatmap · levels]
  V --> M[models.py]
  V --> T[templates/ + app.css]
  C[curriculum_io.py] --> M
  CMD[management commands<br/>seed_curriculum · export_curriculum<br/>render_readmes · sync_maintainers] --> C
  J[(curriculum.json)] <--> C
```

| Module | Job |
| --- | --- |
| `models.py` | Data model (below) |
| `views.py` | Every page; permission checks live here (`can_see`, `visible_q`, staff-only mixins) |
| `progress.py` | Pure progress maths per learner: today's day from their start date, streaks, heatmap grid |
| `curriculum_io.py` | Load `curriculum.json` into the database, export it back, render the week READMEs |
| `templates/`, `static/tracker/app.css` | Server-rendered HTML, one stylesheet, no build |

## Data model

```mermaid
erDiagram
  WEEK ||--o{ DAY : has
  WEEK ||--o{ RESOURCE : lists
  DAY ||--o{ RESOURCE : "day-specific"
  USER ||--|| PROFILE : has
  STUDYGROUP ||--o{ PROFILE : "up to 4"
  USER ||--o{ TICK : ticks
  DAY ||--o{ TICK : ""
  USER ||--o{ TASK : "own tasks"
  USER ||--o{ NOTE : "private notes"
  USER ||--o{ RESOURCE : "own resources (owner set)"
  USER ||--o{ SUBMISSION : submits
  WEEK ||--o{ SUBMISSION : "one branch per user"
  SUBMISSION ||--o{ COMMENT : reviewed
  USER ||--o{ CHECKIN : "weekly check-in"
  WEEK ||--o{ CHECKIN : ""
  USER ||--o{ SCORECARD : "weekly"
```

- **Official curriculum** = `Week`, `Day` and `Resource` with no owner. Only maintainers (staff) edit it.
- **Personal layer** = everything with a user: ticks, tasks, notes, own resources, submissions, check-ins, scorecards.
- **Days are relative.** A learner's "today" is `start_date + n days`, so anyone can start any time.

## Who sees what

| Data | Owner | Study group | Everyone signed in | Maintainers |
| --- | --- | --- | --- | --- |
| Own tasks, own resources, notes | ✓ | | | ✓ (admin) |
| Ticks, streak, heatmap, scorecards | ✓ | ✓ | | ✓ |
| Submissions and check-ins: "My study group" | ✓ | ✓ (and can review) | | ✓ |
| Submissions and check-ins: "Everyone" | ✓ | ✓ | ✓ | ✓ |
| Username, week and streak on the Hub | ✓ | ✓ | only if opted in | ✓ |

Every rule above has a test in `tracker/tests/`.

## Security

- HTTPS only, HSTS, secure and HTTP-only cookies, CSRF on every form, `X-Frame-Options: DENY`, no third-party scripts.
- Passwords: Django's PBKDF2 hashing, minimum 10 characters, common-password check.
- Login and sign-up rate limits per IP (database cache, shared across workers).
- Admin at a secret path (`ADMIN_URL`). Maintainers are set by the `MAINTAINERS` env var, not in code.
- User Markdown is sanitised (`nh3`) before rendering. Uploads are off by default; when on, they're only served to signed-in users.
- CI blocks deploys on known-vulnerable dependencies (`pip-audit`). CodeQL scans weekly. Dependabot keeps pins fresh.
- Personal data: export and delete-account built in (UK GDPR rights). See [privacy notice](../dashboard/tracker/templates/tracker/_privacy.html).

## Curriculum flow

```mermaid
flowchart LR
  I[Issue or PR edits curriculum.json] --> CI[CI: JSON loads,<br/>READMEs match]
  CI --> M[Merge to main]
  M --> D[Deploy runs seed_curriculum<br/>adds new weeks/days]
  E[Maintainer edits in dashboard] --> X[export_curriculum --readmes] --> I
```
