from django.contrib import admin

from .models import CheckIn, Comment, Day, Note, Profile, Resource, Scorecard, StudyGroup, Submission, Task, Tick, Week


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
    list_display = ["title", "user", "day", "status", "visibility", "created"]
    list_filter = ["status", "visibility"]


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "start_date", "group", "github", "email_updates", "show_in_community"]
    list_filter = ["email_updates", "show_in_community"]


@admin.register(StudyGroup)
class StudyGroupAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "created_by", "created"]


@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ["user", "week", "visibility", "created"]


admin.site.register([Task, Tick, Comment, Scorecard, Note])
admin.site.site_header = "Get Cracked Robotics admin"
