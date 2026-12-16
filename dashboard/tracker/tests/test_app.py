import datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tracker import progress
from tracker.curriculum_io import export_curriculum, import_curriculum, load
from tracker.models import Buddy, Day, Resource, Submission, Task, Tick

User = get_user_model()


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        import_curriculum(load())

    def make(self, name, staff=False, start=None):
        u = User.objects.create_user(name, password="pass12345!", is_staff=staff)
        p = progress.profile_of(u)
        p.start_date = start or timezone.localdate()
        p.save()
        return u


class CurriculumTests(Base):
    def test_full_plan_loaded(self):
        self.assertEqual(Day.objects.count(), 140)

    def test_export_round_trip(self):
        data, exported = load(), export_curriculum()
        self.assertEqual(data["weeks"], exported["weeks"])

    def test_update_overwrites_official_content(self):
        data = load()
        data["weeks"][0]["days"][0]["title"] = "Changed title"
        import_curriculum(data, update=True)
        self.assertEqual(Day.objects.get(week__number=1, position=1).title, "Changed title")


class FlowTests(Base):
    def test_signup_is_open_and_lands_on_day_one(self):
        r = self.client.post(reverse("signup"), {"username": "ada", "password1": "pass12345!xyz",
                                                 "password2": "pass12345!xyz", "start_date": timezone.localdate()})
        self.assertRedirects(r, reverse("today"))
        r = self.client.get(reverse("today"))
        self.assertContains(r, Day.objects.get(week__number=1, position=1).title)

    def test_today_follows_start_date(self):
        u = self.make("bo", start=timezone.localdate() - datetime.timedelta(days=9))
        self.client.force_login(u)
        r = self.client.get(reverse("today"))
        self.assertEqual(r.context["day"].index, 9)

    def test_tick_toggles(self):
        u = self.make("cy")
        self.client.force_login(u)
        d = Day.objects.get(week__number=1, position=1)
        self.client.post(reverse("tick", args=[d.pk, "learn"]))
        self.assertTrue(Tick.objects.filter(user=u, day=d, item="learn").exists())
        self.client.post(reverse("tick", args=[d.pk, "learn"]))
        self.assertFalse(Tick.objects.filter(user=u, day=d, item="learn").exists())

    def test_streak_counts_full_days(self):
        u = self.make("di", start=timezone.localdate() - datetime.timedelta(days=2))
        days = progress.all_days()
        for d in days[:3]:
            for k, _, _ in d.checklist(user=u):
                Tick.objects.create(user=u, day=d, item=k)
        st = progress.stats(u, days)
        self.assertEqual((st["streak"], st["days_done"]), (3, 3))


class PermissionTests(Base):
    def test_own_tasks_are_private(self):
        a, b = self.make("ann"), self.make("ben")
        d = Day.objects.get(week__number=1, position=1)
        Task.objects.create(day=d, owner=a, text="secret extra reading")
        self.client.force_login(b)
        self.assertNotContains(self.client.get(d.get_absolute_url()), "secret extra reading")
        self.client.force_login(a)
        self.assertContains(self.client.get(d.get_absolute_url()), "secret extra reading")

    def test_learners_cannot_edit_official_content(self):
        u = self.make("eve")
        self.client.force_login(u)
        d = Day.objects.first()
        self.assertEqual(self.client.get(reverse("day_edit", args=[d.pk])).status_code, 403)
        r = Resource.objects.filter(owner__isnull=True).first()
        self.assertEqual(self.client.get(reverse("resource_edit", args=[r.pk])).status_code, 403)

    def test_maintainers_can_edit_official_content(self):
        self.client.force_login(self.make("max", staff=True))
        d = Day.objects.first()
        self.assertEqual(self.client.get(reverse("day_edit", args=[d.pk])).status_code, 200)

    def test_submissions_visible_only_to_mutual_buddies(self):
        a, b, c = self.make("amy"), self.make("bob"), self.make("cat")
        sub = Submission.objects.create(day=Day.objects.first(), user=a, title="EKF", link="https://github.com/x/y/pull/1")
        Buddy.objects.create(from_user=a, to_user=b)
        self.client.force_login(b)
        self.assertEqual(self.client.get(sub.get_absolute_url()).status_code, 404)  # one-way only
        Buddy.objects.create(from_user=b, to_user=a)
        self.assertEqual(self.client.get(sub.get_absolute_url()).status_code, 200)
        self.client.force_login(c)
        self.assertEqual(self.client.get(sub.get_absolute_url()).status_code, 404)

    def test_buddy_can_review_but_not_own_work(self):
        a, b = self.make("ali"), self.make("bea")
        Buddy.objects.create(from_user=a, to_user=b)
        Buddy.objects.create(from_user=b, to_user=a)
        sub = Submission.objects.create(day=Day.objects.first(), user=a, title="PID", notes="done")
        self.client.force_login(a)
        self.client.post(sub.get_absolute_url(), {"status": "approved"})
        sub.refresh_from_db()
        self.assertEqual(sub.status, "submitted")
        self.client.force_login(b)
        self.client.post(sub.get_absolute_url(), {"status": "approved", "text": "Nice tuning"})
        sub.refresh_from_db()
        self.assertEqual(sub.status, "approved")
        self.assertEqual(sub.comments.count(), 1)

    def test_pages_render(self):
        u = self.make("zed")
        self.client.force_login(u)
        for name, args in [("today", []), ("weeks", []), ("week", [1]), ("progress", []), ("submissions", []),
                           ("account", []), ("submission_add", [Day.objects.first().pk])]:
            self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200, name)
