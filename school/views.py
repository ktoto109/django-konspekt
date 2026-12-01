import json

from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .checks import evaluate
from .content import LEVELS, LESSONS, TOTAL_LESSONS, TOTAL_MINUTES, TOTAL_TASKS, get_lesson, get_task, tasks_for
from .render import render_theory


@ensure_csrf_cookie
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


@ensure_csrf_cookie
def lesson_detail(request, slug):
    item = get_lesson(slug)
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


@ensure_csrf_cookie
def practice(request):
    groups = []
    for item in LESSONS:
        tasks = tasks_for(item["lesson"])
        groups.append(
            {
                "level": item["level"],
                "lesson": item["lesson"],
                "tasks": tasks,
            }
        )
    return render(
        request,
        "school/practice.html",
        {
            "groups": groups,
            "total_tasks": TOTAL_TASKS,
            "total_lessons": TOTAL_LESSONS,
        },
    )


@require_POST
def check_task(request, slug):
    item = get_task(slug)
    if item is None:
        raise Http404("Задача не найдена")

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "message": "Не удалось прочитать ответ."}, status=400)

    answer = str(payload.get("answer", ""))[:5000]
    ok, message = evaluate(item["task"], answer)
    return JsonResponse({"ok": ok, "message": message})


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
