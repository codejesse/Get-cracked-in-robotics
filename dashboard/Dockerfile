# Runs anywhere that runs containers (Fly.io, Railway, a VPS). Build from the repo root:
#   docker build -f dashboard/Dockerfile -t gcr .
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY dashboard/requirements.txt dashboard/requirements.txt
RUN pip install --no-cache-dir -r dashboard/requirements.txt
COPY curriculum curriculum
COPY dashboard dashboard
WORKDIR /app/dashboard
RUN DEBUG=0 SECRET_KEY=build-only python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed_curriculum && python manage.py sync_maintainers && gunicorn gcr.wsgi:application --bind 0.0.0.0:${PORT:-8000}"]
