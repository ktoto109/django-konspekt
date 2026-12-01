"""Общие функции: гость, прогресс, поиск следующего урока."""

from .models import Learner, Lesson, LessonProgress, Task, TaskProgress


def get_learner(request):
    """Возвращает (и при необходимости создаёт) профиль гостя для сессии."""
    key = request.session.session_key
    if not key:
        request.session.create()
        key = request.session.session_key
    learner, _ = Learner.objects.get_or_create(key=key)
    return learner


def find_learner(request):
    """Не создаёт запись, если гость ещё ничего не делал."""
    key = request.session.session_key
    if not key:
        return None
    return Learner.objects.filter(key=key).first()


def progress_maps(learner):
    done_lessons = set()
    quiz_by_lesson = {}
    solved_tasks = set()
    attempts_by_task = {}
    if learner is not None:
        for row in LessonProgress.objects.filter(learner=learner):
            if row.theory_done:
                done_lessons.add(row.lesson_id)
            quiz_by_lesson[row.lesson_id] = row
        for row in TaskProgress.objects.filter(learner=learner):
            if row.solved:
                solved_tasks.add(row.task_id)
            attempts_by_task[row.task_id] = row.attempts
    return {
        "done_lessons": done_lessons,
        "quiz": quiz_by_lesson,
        "solved_tasks": solved_tasks,
        "attempts": attempts_by_task,
    }


def next_lesson(learner):
    lessons = list(Lesson.objects.select_related("level").order_by("level__order", "order"))
    if not lessons:
        return None
    if learner is None:
        return lessons[0]
    done = set(
        LessonProgress.objects.filter(learner=learner, theory_done=True).values_list("lesson_id", flat=True)
    )
    for lesson in lessons:
        if lesson.id not in done:
            return lesson
    return lessons[-1]


def overall_stats(learner):
    total_lessons = Lesson.objects.count()
    total_tasks = Task.objects.count()
    done_lessons = 0
    solved_tasks = 0
    if learner is not None:
        done_lessons = LessonProgress.objects.filter(learner=learner, theory_done=True).count()
        solved_tasks = TaskProgress.objects.filter(learner=learner, solved=True).count()
    total = total_lessons + total_tasks
    percent = round((done_lessons + solved_tasks) * 100 / total) if total else 0
    return {
        "total_lessons": total_lessons,
        "total_tasks": total_tasks,
        "done_lessons": done_lessons,
        "solved_tasks": solved_tasks,
        "percent": percent,
    }
