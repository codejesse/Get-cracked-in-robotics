"""Rewrite weeks/**/README.md from curriculum/curriculum.json (no database needed)."""
from django.conf import settings
from django.core.management.base import BaseCommand

from tracker.curriculum_io import load, render_readmes


class Command(BaseCommand):
    help = "Rewrite the week and day READMEs from curriculum/curriculum.json"

    def handle(self, *args, **kw):
        n = render_readmes(load(), settings.CURRICULUM_PATH.parent.parent)
        self.stdout.write(self.style.SUCCESS(f"Wrote {n} README files"))
