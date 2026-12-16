"""Give maintainer rights (staff + admin) to the usernames listed in the MAINTAINERS env var.

Lets you promote accounts on hosts without a shell: sign up normally, add your username to
MAINTAINERS (comma-separated), redeploy.
"""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Make the users in MAINTAINERS staff and superusers"

    def handle(self, *args, **kw):
        names = [n.strip() for n in os.environ.get("MAINTAINERS", "").split(",") if n.strip()]
        n = get_user_model().objects.filter(username__in=names).update(is_staff=True, is_superuser=True)
        self.stdout.write(f"Maintainers: {n} of {len(names)} found")
