from django.http import Http404, HttpResponse
from django.shortcuts import render

from .content import (
    LESSONS,
    TOTAL_LESSONS,
    TOTAL_TASKS,
    get_lesson,
    get_track,
    modules_for_track,
    quizzes_for,
    tasks_for,
    track_slug_for_level,
    track_stats,
)
from .render import render_theory


def home(request, track_slug="django"):
    track = get_track(track_slug)
    if track is None:
        raise Http404("Раздел не найден")

    raw_modules = modules_for_track(track_slug)
    modules = [
        {
            "level": module["level"],
            "lessons": module["lessons"],
            "task_count": sum(len(lesson["tasks"]) for lesson in module["lessons"]),
        }
        for module in raw_modules
    ]
    stats = track_stats(raw_modules)

    return render(
        request,
        "school/home.html",
        {
            "track": track,
            "active_track": track_slug,
            "modules": modules,
            "total_lessons": stats["lessons"],
            "total_tasks": stats["tasks"],
            "total_minutes": stats["minutes"],
        },
    )


def lesson_detail(request, slug):
    item = get_lesson(slug)
    if item is None:
        raise Http404("Урок не найден")

    level = item["level"]
    lesson = item["lesson"]
    body, toc = render_theory(lesson["theory"])
    tasks = tasks_for(lesson)
    quizzes = quizzes_for(lesson)

    track_lessons = [
        row for row in LESSONS if row["level"]["track"] == level["track"]
    ]
    index = next(
        (
            i
            for i, row in enumerate(track_lessons)
            if row["lesson"]["slug"] == slug
        ),
        None,
    )
    if index is None:
        raise Http404("Урок не найден в разделе")
    previous_item = track_lessons[index - 1] if index > 0 else None
    next_item = track_lessons[index + 1] if index + 1 < len(track_lessons) else None

    return render(
        request,
        "school/lesson.html",
        {
            "level": level,
            "lesson": lesson,
            "body": body,
            "toc": toc,
            "tasks": tasks,
            "quizzes": quizzes,
            "previous_item": previous_item,
            "next_item": next_item,
            "active_track": track_slug_for_level(level),
        },
    )


def practice(request):
    groups = [
        {
            "level": item["level"],
            "lesson": item["lesson"],
            "tasks": tasks_for(item["lesson"]),
        }
        for item in LESSONS
    ]
    return render(
        request,
        "school/practice.html",
        {
            "groups": groups,
            "total_tasks": TOTAL_TASKS,
            "total_lessons": TOTAL_LESSONS,
            "active_track": "tasks",
        },
    )


def robots_txt(request):
    content = "\n".join(
        [
            "User-agent: *",
            "Disallow: /admin/",
            "Allow: /",
            "",
        ]
    )
    return HttpResponse(content, content_type="text/plain; charset=utf-8")
