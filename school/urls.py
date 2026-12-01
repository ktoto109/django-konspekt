from django.urls import path

from . import views

app_name = "school"

urlpatterns = [
    path("", views.home, name="home"),
    path("lesson/<slug:slug>/", views.lesson_detail, name="lesson"),
    path("practice/", views.practice, name="practice"),
    path("api/tasks/<slug:slug>/check/", views.check_task, name="check_task"),
    path("robots.txt", views.robots_txt, name="robots"),
]
