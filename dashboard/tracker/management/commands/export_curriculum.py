"""Save the official curriculum from the database back to the repo.

    python manage.py export_curriculum              # writes curriculum/curriculum.json
    python manage.py export_curriculum --readmes    # also rewrites weeks/**/README.md
"""
import json

from django.conf import settings
from django.core.management.base import BaseCommand

from tracker.curriculum_io import export_curriculum, render_readmes


class Command(BaseCommand):
    help = "Write the official curriculum to curriculum/curriculum.json (and optionally the week READMEs)"

    def add_arguments(self, parser):
        parser.add_argument("--readmes", action="store_true")

    def handle(self, *args, readmes=False, **kw):
        data = export_curriculum()
        settings.CURRICULUM_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        self.stdout.write(f"Wrote {settings.CURRICULUM_PATH}")
        if readmes:
            n = render_readmes(data, settings.CURRICULUM_PATH.parent.parent)
            self.stdout.write(f"Wrote {n} README files")
