import json

from django.contrib import messages
from django.db.models import Count, Sum
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .checks import evaluate
from .models import Lesson, LessonProgress, Level, Task, TaskProgress
from .render import render_theory
from .services import (
    find_learner,
    get_learner,
    next_lesson,
    overall_stats,
    progress_maps,
)


def _decorate(view):
    return ensure_csrf_cookie(view)


def _lesson_sequence():
    return list(Lesson.objects.select_related("level").order_by("level__order", "order"))


@_decorate
def home(request):
    learner = find_learner(request)
    maps = progress_maps(learner)
    stats = overall_stats(learner)
    levels = list(
        Level.objects.annotate(
            lesson_count=Count("lessons", distinct=True),
            total_minutes=Sum("lessons__minutes"),
        )
        .prefetch_related("lessons")
        .order_by("order")
    )
    for level in levels:
        lessons = list(level.lessons.all())
        level.lesson_total = len(lessons)
        level.done_count = sum(1 for item in lessons if item.id in maps["done_lessons"])
        level.percent = round(level.done_count * 100 / level.lesson_total) if level.lesson_total else 0

    up_next = next_lesson(learner)
    solved_recent = []
    if learner is not None:
        solved_recent = list(
            TaskProgress.objects.filter(learner=learner, solved=True)
            .select_related("task", "task__lesson")
            .order_by("-updated")[:3]
        )

    return render(
        request,
        "school/home.html",
        {
            "levels": levels,
            "stats": stats,
            "up_next": up_next,
            "solved_recent": solved_recent,
            "total_minutes": sum(level.total_minutes or 0 for level in levels),
        },
    )


@_decorate
def level_detail(request, slug):
    level = get_object_or_404(Level, slug=slug)
    learner = find_learner(request)
    maps = progress_maps(learner)

    lessons = list(
        Lesson.objects.filter(level=level)
        .annotate(task_total=Count("tasks", distinct=True))
        .order_by("order")
    )

    solved_by_lesson = {}
    if learner is not None and lessons:
        rows = (
            TaskProgress.objects.filter(
                learner=learner, solved=True, task__lesson__in=lessons
            )
            .values("task__lesson_id")
            .annotate(total=Count("id"))
        )
        solved_by_lesson = {row["task__lesson_id"]: row["total"] for row in rows}

    for item in lessons:
        item.done = item.id in maps["done_lessons"]
        item.solved_count = solved_by_lesson.get(item.id, 0)
        item.quiz_row = maps["quiz"].get(item.id)

    level.total_tasks = sum(item.task_total for item in lessons)
    level.total_minutes = sum(item.minutes for item in lessons)
    level.done_count = sum(1 for item in lessons if item.done)
    level.next_lesson = next((item for item in lessons if not item.done), None)

    return render(
        request,
        "school/level.html",
        {
            "level": level,
            "lessons": lessons,
            "stats": overall_stats(learner),
            "current_level_id": level.id,
        },
    )


@_decorate
def lesson_detail(request, slug):
    lesson = get_object_or_404(Lesson.objects.select_related("level"), slug=slug)
    learner = find_learner(request)
    maps = progress_maps(learner)

    body, toc = render_theory(lesson.theory)
    tasks = list(lesson.tasks.all())
    for item in tasks:
        item.is_solved = item.id in maps["solved_tasks"]
        item.attempts = maps["attempts"].get(item.id, 0)

    sequence = _lesson_sequence()
    index = next((i for i, item in enumerate(sequence) if item.id == lesson.id), None)
    previous_lesson = sequence[index - 1] if index else None
    following_lesson = sequence[index + 1] if index is not None and index + 1 < len(sequence) else None

    progress = maps["quiz"].get(lesson.id)
    return render(
        request,
        "school/lesson.html",
        {
            "lesson": lesson,
            "body": body,
            "toc": toc,
            "tasks": tasks,
            "is_done": lesson.id in maps["done_lessons"],
            "quiz_total": len(lesson.quiz or []),
            "quiz_progress": progress,
            "previous_lesson": previous_lesson,
            "following_lesson": following_lesson,
            "solved_count": sum(1 for item in tasks if item.is_solved),
            "current_level_id": lesson.level_id,
            "current_lesson_id": lesson.id,
        },
    )


@_decorate
def quiz_view(request, slug):
    lesson = get_object_or_404(Lesson.objects.select_related("level"), slug=slug)
    questions = lesson.quiz or []
    if not questions:
        return redirect(lesson.get_absolute_url())

    if request.method == "POST":
        learner = get_learner(request)
        results = []
        score = 0
        for index, question in enumerate(questions):
            raw = request.POST.get(f"q{index}")
            try:
                chosen = int(raw)
            except (TypeError, ValueError):
                chosen = -1
            correct = chosen == question["answer"]
            if correct:
                score += 1
            results.append(
                {
                    "question": question,
                    "chosen": chosen,
                    "correct": correct,
                    "chosen_text": question["options"][chosen] if 0 <= chosen < len(question["options"]) else None,
                    "correct_text": question["options"][question["answer"]],
                }
            )
        progress, _ = LessonProgress.objects.get_or_create(learner=learner, lesson=lesson)
        progress.quiz_total = len(questions)
        progress.quiz_correct = max(progress.quiz_correct, score)
        progress.save()
        return render(
            request,
            "school/quiz_result.html",
            {
                "lesson": lesson,
                "results": results,
                "score": score,
                "total": len(questions),
                "percent": round(score * 100 / len(questions)),
                "current_level_id": lesson.level_id,
                "current_lesson_id": lesson.id,
            },
        )

    return render(
        request,
        "school/quiz.html",
        {
            "lesson": lesson,
            "questions": questions,
            "current_level_id": lesson.level_id,
            "current_lesson_id": lesson.id,
        },
    )


@_decorate
def practice(request):
    learner = find_learner(request)
    maps = progress_maps(learner)
    level_slug = request.GET.get("level", "")
    status = request.GET.get("status", "")

    tasks = list(
        Task.objects.select_related("lesson", "lesson__level").order_by(
            "lesson__level__order", "lesson__order", "order"
        )
    )
    for item in tasks:
        item.is_solved = item.id in maps["solved_tasks"]
        item.attempts = maps["attempts"].get(item.id, 0)

    visible = tasks
    if level_slug:
        visible = [item for item in visible if item.lesson.level.slug == level_slug]
    if status == "done":
        visible = [item for item in visible if item.is_solved]
    elif status == "todo":
        visible = [item for item in visible if not item.is_solved]

    grouped = []
    for item in visible:
        if not grouped or grouped[-1]["lesson"].id != item.lesson_id:
            grouped.append({"lesson": item.lesson, "tasks": []})
        grouped[-1]["tasks"].append(item)

    return render(
        request,
        "school/practice.html",
        {
            "grouped": grouped,
            "levels": Level.objects.all(),
            "level_slug": level_slug,
            "status": status,
            "solved_count": sum(1 for item in tasks if item.is_solved),
            "total_count": len(tasks),
            "visible_count": len(visible),
        },
    )


@_decorate
def task_detail(request, slug):
    task = get_object_or_404(Task.objects.select_related("lesson", "lesson__level"), slug=slug)
    learner = find_learner(request)
    maps = progress_maps(learner)

    sequence = list(
        Task.objects.order_by("lesson__level__order", "lesson__order", "order").values_list("slug", flat=True)
    )
    index = sequence.index(task.slug)
    previous_task = Task.objects.filter(slug=sequence[index - 1]).first() if index > 0 else None
    following_task = (
        Task.objects.filter(slug=sequence[index + 1]).first() if index + 1 < len(sequence) else None
    )

    return render(
        request,
        "school/task.html",
        {
            "task": task,
            "is_solved": task.id in maps["solved_tasks"],
            "attempts": maps["attempts"].get(task.id, 0),
            "previous_task": previous_task,
            "following_task": following_task,
            "related": task.lesson.tasks.exclude(pk=task.pk)[:4],
            "solved_total": len(maps["solved_tasks"]),
            "current_level_id": task.lesson.level_id,
            "current_lesson_id": task.lesson_id,
        },
    )


@_decorate
def dashboard(request):
    learner = find_learner(request)
    maps = progress_maps(learner)
    stats = overall_stats(learner)

    levels = list(Level.objects.prefetch_related("lessons__tasks"))
    level_rows = []
    for level in levels:
        lessons = list(level.lessons.all())
        task_ids = [task.id for item in lessons for task in item.tasks.all()]
        done = sum(1 for item in lessons if item.id in maps["done_lessons"])
        solved = sum(1 for task_id in task_ids if task_id in maps["solved_tasks"])
        level_rows.append(
            {
                "level": level,
                "lessons_total": len(lessons),
                "lessons_done": done,
                "tasks_total": len(task_ids),
                "tasks_solved": solved,
                "percent": round((done + solved) * 100 / (len(lessons) + len(task_ids)))
                if lessons or task_ids
                else 0,
            }
        )

    quiz_rows = list(LessonProgress.objects.filter(learner=learner).select_related("lesson")) if learner else []
    quiz_correct = sum(row.quiz_correct for row in quiz_rows)
    quiz_total = sum(row.quiz_total for row in quiz_rows)
    quiz_percent = round(quiz_correct * 100 / quiz_total) if quiz_total else 0

    recent = []
    if learner is not None:
        recent = list(
            TaskProgress.objects.filter(learner=learner, solved=True)
            .select_related("task", "task__lesson")
            .order_by("-updated")[:6]
        )

    return render(
        request,
        "school/dashboard.html",
        {
            "stats": stats,
            "level_rows": level_rows,
            "quiz_correct": quiz_correct,
            "quiz_total": quiz_total,
            "quiz_percent": quiz_percent,
            "recent": recent,
            "up_next": next_lesson(learner),
        },
    )


@require_POST
def reset_progress(request):
    learner = find_learner(request)
    if learner is not None:
        learner.delete()
    messages.success(request, "Прогресс сброшен. Можно начать заново.")
    return redirect("school:dashboard")


@require_POST
def api_complete_lesson(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    learner = get_learner(request)
    progress, _ = LessonProgress.objects.get_or_create(learner=learner, lesson=lesson)
    progress.theory_done = not progress.theory_done
    progress.save()
    stats = overall_stats(learner)
    return JsonResponse(
        {
            "ok": True,
            "done": progress.theory_done,
            "percent": stats["percent"],
            "done_lessons": stats["done_lessons"],
        }
    )


@require_POST
def api_check_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "message": "Не удалось прочитать ответ."}, status=400)

    answer = str(payload.get("answer", ""))[:5000]
    success, message = evaluate(task, answer)

    learner = get_learner(request)
    progress, _ = TaskProgress.objects.get_or_create(learner=learner, task=task)
    progress.attempts += 1
    progress.last_code = answer
    if success:
        progress.solved = True
    progress.save()
    stats = overall_stats(learner)

    return JsonResponse(
        {
            "ok": success,
            "message": message,
            "attempts": progress.attempts,
            "solved": progress.solved,
            "solution": task.solution if success else None,
            "percent": stats["percent"],
            "solved_total": stats["solved_tasks"],
        }
    )


def robots_txt(request):
    content = "\n".join(
        [
            "User-agent: *",
            "Disallow: /admin/",
            "Disallow: /progress/",
            "Allow: /",
            "",
        ]
    )
    return HttpResponse(content, content_type="text/plain; charset=utf-8")
