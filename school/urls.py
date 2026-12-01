from django.urls import path

from . import views

app_name = "school"

urlpatterns = [
    path("", views.home, name="home"),
    path("robots.txt", views.robots_txt, name="robots"),
    path("module/<slug:slug>/", views.level_detail, name="level"),
    path("lessons/<slug:slug>/", views.lesson_detail, name="lesson"),
    path("lessons/<slug:slug>/quiz/", views.quiz_view, name="quiz"),
    path("practice/", views.practice, name="practice"),
    path("practice/<slug:slug>/", views.task_detail, name="task"),
    path("progress/", views.dashboard, name="dashboard"),
    path("progress/reset/", views.reset_progress, name="reset_progress"),
    path("api/lessons/<int:pk>/complete/", views.api_complete_lesson, name="api_lesson_complete"),
    path("api/tasks/<int:pk>/check/", views.api_check_task, name="api_task_check"),
]
