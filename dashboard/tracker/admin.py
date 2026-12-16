from django.contrib import admin

from .models import Buddy, Comment, Day, Note, Profile, Resource, Scorecard, Submission, Task, Tick, Week


class DayInline(admin.TabularInline):
    model = Day
    fields = ["position", "title", "kind", "hours"]
    extra = 0


@admin.register(Week)
class WeekAdmin(admin.ModelAdmin):
    list_display = ["number", "title", "phase", "fun_name"]
    inlines = [DayInline]


@admin.register(Day)
class DayAdmin(admin.ModelAdmin):
    list_display = ["__str__", "kind", "hours"]
    list_filter = ["week__phase", "kind"]
    search_fields = ["title", "learn", "do"]


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "week", "day", "owner"]
    list_filter = ["kind", "week"]
    search_fields = ["name", "url"]


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ["title", "user", "day", "status", "created"]
    list_filter = ["status"]


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "start_date", "github"]


admin.site.register([Task, Tick, Comment, Scorecard, Note, Buddy])
admin.site.site_header = "Get Cracked Robotics admin"
