# Deploy the dashboard

Recommended free setup: **Render** runs the app, **Neon** holds the database. About 15 minutes.

## 1. Database (Neon)

1. Sign up at [neon.tech](https://neon.tech) and create a project (any region near your users, e.g. London).
2. Copy the connection string. It looks like `postgresql://user:pass@ep-xxx.eu-west-2.aws.neon.tech/neondb?sslmode=require`.

Supabase works the same way: Project settings → Database → Connection string (URI). Use the "session pooler" URI.

## 2. App (Render)

1. Sign up at [render.com](https://render.com) with GitHub.
2. **New → Blueprint**, pick this repo. Render reads [`render.yaml`](../render.yaml).
3. When asked, paste the Neon connection string as `DATABASE_URL`.
4. Deploy. The build installs everything, creates the tables and loads the curriculum.
5. Open `https://get-cracked-robotics.onrender.com` (or whatever name Render gives you) and sign up.

**Make yourself a maintainer** (so you can edit the official curriculum): in Render → your service → Environment, set `MAINTAINERS` to your username(s), comma-separated, and redeploy.

Notes on the free plan:
- The app sleeps after 15 minutes without visitors; the first visit after that takes about a minute.
- There's no permanent disk, so file uploads are off (`ALLOW_UPLOADS=0`). People submit links to GitHub, videos and so on, which is better anyway.
- Custom domain: Render → Settings → Custom domains. Then add it to `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.

## Other hosts

- **PythonAnywhere (free, keeps SQLite and uploads):** clone the repo, make a virtualenv, `pip install -r dashboard/requirements.txt`, point the WSGI file at `dashboard/gcr/wsgi.py`, set the env vars from [`.env.example`](../dashboard/.env.example) in the WSGI file, run `./build.sh` in `dashboard/`, and map `/static/` to `dashboard/staticfiles`.
- **Any container host (Fly.io, Railway, a VPS):** `docker build -f dashboard/Dockerfile -t gcr .` from the repo root, then run it with the env vars set.

## Environment variables

| Name | Required | What it does |
| --- | --- | --- |
| `SECRET_KEY` | yes | Long random string |
| `DEBUG` | yes | `0` in production |
| `ALLOWED_HOSTS` | yes | Your domain(s), comma-separated |
| `CSRF_TRUSTED_ORIGINS` | yes | `https://` + your domain(s) |
| `DATABASE_URL` | recommended | Postgres URL; SQLite if unset |
| `MAINTAINERS` | optional | Usernames that can edit the official curriculum |
| `INVITE_CODE` | optional | Set to make sign-up require a code |
| `ALLOW_UPLOADS` | optional | `1` only if your host keeps files |
| `GITHUB_REPO` | optional | `owner/repo` for "Suggest a change" links |
