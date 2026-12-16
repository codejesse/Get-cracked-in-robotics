#!/usr/bin/env bash
# Build/release step for hosts like Render. Safe to run on every deploy.
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py createcachetable
python manage.py seed_curriculum
python manage.py sync_maintainers
