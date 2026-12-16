# Security

Please don't report security problems in public issues.

Report them through [GitHub's private vulnerability reporting](../../security/advisories/new). We'll reply within a week.

If you host your own dashboard: set `DEBUG=0`, a long random `SECRET_KEY`, and your real domain in `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`. Keep `.env` out of git.
