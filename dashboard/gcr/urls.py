from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib import admin
from django.urls import include, path
from django.views.static import serve

from tracker.views import signup

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/signup/", signup, name="signup"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("tracker.urls")),
    # Uploaded files. Fine for a small private app; use object storage if it grows.
    path("media/<path:path>", login_required(serve), {"document_root": settings.MEDIA_ROOT}),
]
