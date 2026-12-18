import datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tracker import progress
from tracker.curriculum_io import export_curriculum, import_curriculum, load
from tracker.models import CheckIn, Day, Resource, StudyGroup, Submission, Task, Tick, Week

User = get_user_model()


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        import_curriculum(load())

    def make(self, name, staff=False, start=None):
        u = User.objects.create_user(name, email=f"{name}@example.com", password="pass12345!", is_staff=staff)
        p = progress.profile_of(u)
        p.start_date = start or timezone.localdate()
        p.save()
        return u


class CurriculumTests(Base):
    def test_full_plan_loaded(self):
        self.assertEqual(Day.objects.count(), Week.objects.count() * 7)
        self.assertTrue(Week.objects.filter(title__icontains="cybersecurity").exists())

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
        r = self.client.post(reverse("signup"), {"username": "ada", "email": "ada@example.com", "password1": "Robots-are-fun-42",
                                                 "password2": "Robots-are-fun-42", "start_date": timezone.localdate(), "agree": "on"})
        self.assertRedirects(r, reverse("today"))
        r = self.client.get(reverse("today"))
        self.assertContains(r, Day.objects.get(week__number=1, position=1).title)

    def test_signup_requires_privacy_consent(self):
        r = self.client.post(reverse("signup"), {"username": "bad", "email": "b@example.com", "password1": "Robots-are-fun-42",
                                                 "password2": "Robots-are-fun-42", "start_date": timezone.localdate()})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username="bad").exists())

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

    def group_of(self, *users):
        g = StudyGroup.objects.create(name="crew", code=StudyGroup.new_code())
        for u in users:
            p = progress.profile_of(u)
            p.group = g
            p.save()
        return g

    def test_group_submissions_private_public_ones_shared(self):
        a, b, c = self.make("amy"), self.make("bob"), self.make("cat")
        self.group_of(a, b)
        private = Submission.objects.create(day=Day.objects.first(), user=a, title="EKF", link="https://github.com/x/y/pull/1")
        public = Submission.objects.create(day=Day.objects.first(), user=a, title="PID", notes="x", visibility="public")
        self.client.force_login(b)
        self.assertEqual(self.client.get(private.get_absolute_url()).status_code, 200)
        self.client.force_login(c)
        self.assertEqual(self.client.get(private.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.get(public.get_absolute_url()).status_code, 200)

    def test_only_group_members_review(self):
        a, b, c = self.make("ali"), self.make("bea"), self.make("cal")
        self.group_of(a, b)
        sub = Submission.objects.create(day=Day.objects.first(), user=a, title="PID", notes="done", visibility="public")
        for who in (a, c):  # author and outsider can't approve
            self.client.force_login(who)
            self.client.post(sub.get_absolute_url(), {"status": "approved"})
            sub.refresh_from_db()
            self.assertEqual(sub.status, "submitted")
        self.client.force_login(b)
        self.client.post(sub.get_absolute_url(), {"status": "approved", "text": "Nice tuning"})
        sub.refresh_from_db()
        self.assertEqual((sub.status, sub.comments.count()), ("approved", 1))

    def test_group_is_capped_at_four(self):
        users = [self.make(f"u{i}") for i in range(5)]
        g = self.group_of(*users[:4])
        self.client.force_login(users[4])
        self.client.post(reverse("group_join", args=[g.code]))
        self.assertIsNone(progress.profile_of(users[4]).group)

    def test_checkins_respect_visibility(self):
        a, b = self.make("ann2"), self.make("ben2")
        w = Week.objects.get(number=1)
        CheckIn.objects.create(week=w, user=a, text="secret group update")
        CheckIn.objects.create(week=w, user=a, text="public update", visibility="public")
        self.client.force_login(b)
        r = self.client.get(w.get_absolute_url())
        self.assertNotContains(r, "secret group update")
        self.assertContains(r, "public update")

    def test_export_and_delete_account(self):
        u = self.make("gone")
        self.client.force_login(u)
        self.assertEqual(self.client.get(reverse("export_data")).status_code, 200)
        self.client.post(reverse("delete_account"), {"password": "pass12345!"})
        self.assertFalse(User.objects.filter(username="gone").exists())

    def test_health(self):
        self.assertEqual(self.client.get("/healthz").json(), {"status": "ok"})

    def test_pages_render(self):
        u = self.make("zed")
        self.client.force_login(u)
        for name, args in [("today", []), ("weeks", []), ("week", [1]), ("progress", []), ("hub", []), ("group", []),
                           ("account", []), ("guide", []), ("privacy", []), ("submission_add", [Day.objects.first().pk])]:
            self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200, name)


class WeekBranchTests(Base):
    def test_submit_week_branch_builds_links_and_saves_github(self):
        a = self.make("ada")
        self.client.force_login(a)
        url = reverse("week_submit", args=[3])
        r = self.client.get(url)
        self.assertContains(r, "week-03")
        self.assertContains(r, "GitHub username")  # asked for once, since the profile has none
        r = self.client.post(url, {"github": "ada-l", "branch": "week-03", "notes": "linked list", "visibility": "group"})
        sub = Submission.objects.get(user=a, week__number=3)
        self.assertRedirects(r, sub.get_absolute_url())
        self.assertEqual(sub.repo, "https://github.com/ada-l/Get-cracked-in-robotics")
        self.assertEqual(sub.link, "https://github.com/ada-l/Get-cracked-in-robotics/tree/week-03")
        self.assertIn("compare/main...ada-l:Get-cracked-in-robotics:week-03", sub.compare_url)
        self.assertTrue(sub.folder.startswith("weeks/w03-"))
        a.profile.refresh_from_db()
        self.assertEqual(a.profile.github, "ada-l")
        page = self.client.get(sub.get_absolute_url())
        self.assertContains(page, "Review changes")

    def test_one_submission_per_week_and_fixes_requeue(self):
        a = self.make("ada")
        a.profile.github = "ada-l"
        a.profile.save()
        self.client.force_login(a)
        url = reverse("week_submit", args=[2])
        self.assertNotContains(self.client.get(url), "GitHub username")
        self.client.post(url, {"branch": "week-02", "notes": "v1", "visibility": "group"})
        Submission.objects.filter(user=a).update(status="changes")
        self.client.post(url, {"branch": "week-02", "notes": "v2, fixed", "visibility": "public"})
        subs = Submission.objects.filter(user=a, week__number=2)
        self.assertEqual(subs.count(), 1)
        self.assertEqual((subs[0].notes, subs[0].status, subs[0].visibility), ("v2, fixed", "submitted", "public"))

    def test_rejects_bad_branch_and_respects_custom_repo(self):
        a = self.make("ada")
        a.profile.repo = "https://github.com/codejesse/Get-cracked-in-robotics.git"
        a.profile.save()
        self.client.force_login(a)
        url = reverse("week_submit", args=[1])
        r = self.client.post(url, {"branch": "week 01; rm -rf", "visibility": "group"})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Submission.objects.exists())
        self.client.post(url, {"branch": "week-01", "visibility": "group"})
        sub = Submission.objects.get()
        self.assertEqual(sub.compare_url, "https://github.com/codejesse/Get-cracked-in-robotics/compare/main...week-01")

    def test_group_sees_branch_on_day_week_and_hub(self):
        a, b = self.make("ada"), self.make("bob")
        g = StudyGroup.objects.create(name="g", code=StudyGroup.new_code(), created_by=a)
        for u in (a, b):
            u.profile.group, u.profile.github = g, u.username
            u.profile.save()
        self.client.force_login(a)
        self.client.post(reverse("week_submit", args=[1]), {"branch": "week-01", "visibility": "group"})
        self.client.force_login(b)
        day = Day.objects.get(week__number=1, position=2)
        self.assertContains(self.client.get(day.get_absolute_url()), "week-01")
        self.assertContains(self.client.get(reverse("week", args=[1])), "week-01")
        self.assertContains(self.client.get(reverse("hub")), "week-01")
        self.assertContains(self.client.get(reverse("guide")), "scripts/week.sh")
