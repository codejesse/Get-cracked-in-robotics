from django.urls import path

from . import views as v

urlpatterns = [
    path("", v.day_view, name="today"),
    path("day/<int:pk>/", v.day_view, name="day"),
    path("day/<int:pk>/edit/", v.DayUpdate.as_view(), name="day_edit"),
    path("day/<int:pk>/tick/<str:item>/", v.tick, name="tick"),
    path("day/<int:pk>/tasks/add/", v.add_task, name="task_add"),
    path("tasks/<int:pk>/delete/", v.delete_task, name="task_delete"),
    path("day/<int:pk>/notes/", v.save_note, name="note_save"),
    path("account/", v.account, name="account"),
    path("day/<int:day>/submit/", v.SubmissionCreate.as_view(), name="submission_add"),
    path("weeks/", v.weeks, name="weeks"),
    path("week/<int:number>/", v.week_view, name="week"),
    path("week/<int:number>/edit/", v.WeekUpdate.as_view(), name="week_edit"),
    path("week/<int:number>/scorecard/", v.scorecard, name="scorecard"),
    path("week/<int:number>/resources/add/", v.ResourceCreate.as_view(), name="resource_add"),
    path("resources/<int:pk>/edit/", v.ResourceUpdate.as_view(), name="resource_edit"),
    path("resources/<int:pk>/delete/", v.ResourceDelete.as_view(), name="resource_delete"),
    path("progress/", v.progress_view, name="progress"),
    path("submissions/", v.submissions, name="submissions"),
    path("submissions/<int:pk>/", v.submission_view, name="submission"),
    path("submissions/<int:pk>/edit/", v.SubmissionUpdate.as_view(), name="submission_edit"),
    path("submissions/<int:pk>/delete/", v.SubmissionDelete.as_view(), name="submission_delete"),
]
