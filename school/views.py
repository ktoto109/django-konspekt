from django.http import Http404, HttpResponse
from django.shortcuts import render

from .content import LEVELS, LESSONS, TOTAL_LESSONS, TOTAL_MINUTES, TOTAL_TASKS, tasks_for
from .render import render_theory


def home(request):
    modules = []
    for module in LEVELS:
        level = module["level"]
        modules.append(
            {
                "level": level,
                "lessons": module["lessons"],
                "task_count": sum(len(lesson["tasks"]) for lesson in module["lessons"]),
            }
        )
    return render(
        request,
        "school/home.html",
        {
            "modules": modules,
            "total_lessons": TOTAL_LESSONS,
            "total_tasks": TOTAL_TASKS,
            "total_minutes": TOTAL_MINUTES,
        },
    )


def lesson_detail(request, slug):
    item = next((row for row in LESSONS if row["lesson"]["slug"] == slug), None)
    if item is None:
        raise Http404("Урок не найден")

    level = item["level"]
    lesson = item["lesson"]
    body, toc = render_theory(lesson["theory"])
    tasks = tasks_for(lesson)

    index = next(i for i, row in enumerate(LESSONS) if row["lesson"]["slug"] == slug)
    previous_item = LESSONS[index - 1] if index > 0 else None
    next_item = LESSONS[index + 1] if index + 1 < len(LESSONS) else None

    return render(
        request,
        "school/lesson.html",
        {
            "level": level,
            "lesson": lesson,
            "body": body,
            "toc": toc,
            "tasks": tasks,
            "previous_item": previous_item,
            "next_item": next_item,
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
