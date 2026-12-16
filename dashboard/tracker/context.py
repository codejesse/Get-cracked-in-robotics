from django.conf import settings


def glance(request):
    return {"github_repo": settings.GITHUB_REPO}
