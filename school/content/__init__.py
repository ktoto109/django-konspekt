"""Учебный контент и простые функции доступа к нему.

Django-уроки лежат в Python-модулях, React/Next.js — в react_next.json.
Никакой базы данных: всё читается из файлов.
"""

import json
from pathlib import Path

from . import module1, module2, module3, module4, sql_guide

DJANGO_MODULES = [module1, module2, module3, module4]

LEVELS = []
for module in DJANGO_MODULES:
    level = dict(module.LEVEL)
    level["track"] = "Django"
    LEVELS.append({"level": level, "lessons": module.LESSONS})

WEB_LEVELS = json.loads(
    (Path(__file__).with_name("react_next.json")).read_text(encoding="utf-8")
)

NORMALIZED_WEB_LEVELS = []
for item in WEB_LEVELS:
    if "level" in item:
        normalized = item
    else:
        level = {
            key: item[key]
            for key in (
                "slug",
                "title",
                "subtitle",
                "description",
                "order",
                "track",
                "accent",
            )
            if key in item
        }
        normalized = {"level": level, "lessons": item["lessons"]}

    for lesson in normalized["lessons"]:
        lesson.setdefault("quiz", [])
    NORMALIZED_WEB_LEVELS.append(normalized)

WEB_LEVELS = NORMALIZED_WEB_LEVELS
LEVELS.extend(WEB_LEVELS)
LEVELS.extend(sql_guide.LEVELS)

TRACKS = [
    {
        "slug": "django",
        "title": "Django",
        "heading": "Django: коротко и по делу",
        "description": "Маршруты, модели, ORM, формы и деплой.",
    },
    {
        "slug": "react",
        "title": "React",
        "heading": "React: коротко и по делу",
        "description": "Компоненты, JSX, состояние, эффекты и контекст.",
    },
    {
        "slug": "next",
        "title": "Next.js",
        "heading": "Next.js: коротко и по делу",
        "description": "App Router, данные, Server Actions и деплой.",
    },
    {
        "slug": "sql",
        "title": "SQL",
        "heading": "SQL: коротко и по делу",
        "description": "Таблицы, SELECT, JOIN, агрегаты и изменения данных.",
    },
]

TRACK_BY_SLUG = {track["slug"]: track for track in TRACKS}
TRACK_SLUG_BY_TITLE = {track["title"]: track["slug"] for track in TRACKS}

TOTAL_LESSONS = sum(len(module["lessons"]) for module in LEVELS)
TOTAL_TASKS = sum(len(item["tasks"]) for module in LEVELS for item in module["lessons"])
TOTAL_MINUTES = sum(item["minutes"] for module in LEVELS for item in module["lessons"])

LESSONS = [
    {"level": module["level"], "lesson": lesson}
    for module in LEVELS
    for lesson in module["lessons"]
]
LESSON_INDEX = {item["lesson"]["slug"]: item for item in LESSONS}


def get_track(slug):
    return TRACK_BY_SLUG.get(slug)


def modules_for_track(slug):
    track = get_track(slug)
    if track is None:
        return []
    return [module for module in LEVELS if module["level"]["track"] == track["title"]]


def track_slug_for_level(level):
    return TRACK_SLUG_BY_TITLE.get(level.get("track", "Django"), "django")


def track_stats(modules):
    lessons = [lesson for module in modules for lesson in module["lessons"]]
    return {
        "lessons": len(lessons),
        "tasks": sum(len(lesson["tasks"]) for lesson in lessons),
        "minutes": sum(lesson["minutes"] for lesson in lessons),
    }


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


def quizzes_for(lesson):
    """Вопросы «Проверь себя» с готовым текстом правильного ответа."""
    result = []
    for question in lesson.get("quiz", []):
        options = list(question.get("options", []))
        answer_index = question.get("answer")
        answer = ""
        if isinstance(answer_index, int) and 0 <= answer_index < len(options):
            answer = options[answer_index]
        result.append(
            {
                "q": question.get("q", ""),
                "options": options,
                "answer": answer,
                "explain": question.get("explain", ""),
            }
        )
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
