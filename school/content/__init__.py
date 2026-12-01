"""Учебный контент и простые функции доступа к нему.

Никакой базы данных: уроки и задачи лежат в Python-модулях.
"""

from . import module1, module2, module3, module4

MODULES = [module1, module2, module3, module4]

LEVELS = [{"level": module.LEVEL, "lessons": module.LESSONS} for module in MODULES]

TOTAL_LESSONS = sum(len(module["lessons"]) for module in LEVELS)
TOTAL_TASKS = sum(len(item["tasks"]) for module in LEVELS for item in module["lessons"])
TOTAL_MINUTES = sum(item["minutes"] for module in LEVELS for item in module["lessons"])

LESSONS = [
    {"level": module["level"], "lesson": lesson}
    for module in LEVELS
    for lesson in module["lessons"]
]
LESSON_INDEX = {item["lesson"]["slug"]: item for item in LESSONS}


def get_lesson(slug):
    return LESSON_INDEX.get(slug)


def tasks_for(lesson):
    """Задачи урока с короткими id для якорей: lesson-slug-1, ..."""
    result = []
    for number, task in enumerate(lesson["tasks"], start=1):
        item = dict(task)
        item["slug"] = f"{lesson['slug']}-{number}"
        item["number"] = number
        result.append(item)
    return result


TASKS = []
for _item in LESSONS:
    for _task in tasks_for(_item["lesson"]):
        TASKS.append(
            {
                "level": _item["level"],
                "lesson": _item["lesson"],
                "task": _task,
            }
        )

TASK_INDEX = {item["task"]["slug"]: item for item in TASKS}


def get_task(slug):
    return TASK_INDEX.get(slug)
