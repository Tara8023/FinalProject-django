from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("challenges/", views.challenge_list, name="challenge_list"),
    path("challenges/<int:pk>/", views.challenge_detail, name="challenge_detail"),

    path("challenges/create/", views.create_challenge, name="create_challenge"),
    path("challenges/<int:pk>/edit/", views.edit_challenge, name="edit_challenge"),
    path("challenges/<int:pk>/delete/", views.delete_challenge, name="delete_challenge"),

    path("challenges/<int:challenge_id>/join/", views.join_challenge, name="join_challenge_with_id"),

    path("participations/<int:participation_id>/submit/", views.submit_progress, name="submit_progress"),

    path("participations/<int:participation_id>/evaluate/", views.evaluate_participation, name="evaluate_participation"),

    path("dashboard/teacher/", views.dashboard_teacher, name="dashboard_teacher"),
    path("dashboard/student/", views.dashboard_student, name="dashboard_student"),
]
