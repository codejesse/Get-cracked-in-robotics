from django.conf import settings
from django.contrib import admin
from django.contrib.auth.decorators import login_required
from django.urls import include, path
from django.views.static import serve

from tracker.views import ThrottledLogin, signup

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("accounts/signup/", signup, name="signup"),
    path("accounts/login/", ThrottledLogin.as_view(), name="login"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("tracker.urls")),
    # Uploaded files, only for signed-in users. Off by default on hosts without a disk (ALLOW_UPLOADS=0).
    path("media/<path:path>", login_required(serve), {"document_root": settings.MEDIA_ROOT}),
]
