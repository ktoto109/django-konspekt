from django.urls import path

from . import views

app_name = "school"

urlpatterns = [
    path("", views.home, name="home"),
    path("react/", views.home, {"track_slug": "react"}, name="react"),
    path("next/", views.home, {"track_slug": "next"}, name="next"),
    path("sql/", views.home, {"track_slug": "sql"}, name="sql"),
    path("lesson/<slug:slug>/", views.lesson_detail, name="lesson"),
    path("practice/", views.practice, name="practice"),
    path("robots.txt", views.robots_txt, name="robots"),
]
