"""Load curriculum/curriculum.json into the database.

    python manage.py seed_curriculum            # add anything missing; keeps edits made in the dashboard
    python manage.py seed_curriculum --update   # make the database match the file (after merging a PR)
"""
from django.core.management.base import BaseCommand

from tracker.curriculum_io import import_curriculum, load


class Command(BaseCommand):
    help = "Load the official curriculum from curriculum/curriculum.json"

    def add_arguments(self, parser):
        parser.add_argument("--update", action="store_true", help="Overwrite official content with the file")

    def handle(self, *args, update=False, **kw):
        made, changed = import_curriculum(load(), update=update)
        self.stdout.write(self.style.SUCCESS(f"Curriculum loaded: {made} new weeks/days, {changed} weeks updated."))
