from django.core.management.base import BaseCommand
from django.db import transaction

from school.content import LEVELS, TOTAL_LESSONS, TOTAL_TASKS
from school.models import Lesson, Level, Task


class Command(BaseCommand):
    help = "Заполняет базу учебным контентом (идемпотентно)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--fresh",
            action="store_true",
            help="Удалить уроки, задачи и модули перед загрузкой (прогресс гостей тоже удалится).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["fresh"]:
            Task.objects.all().delete()
            Lesson.objects.all().delete()
            Level.objects.all().delete()
            self.stdout.write(self.style.WARNING("Старый контент удалён."))

        lessons_count = 0
        tasks_count = 0

        for module in LEVELS:
            level_data = module["level"]
            level, _ = Level.objects.update_or_create(
                slug=level_data["slug"],
                defaults={
                    "title": level_data["title"],
                    "subtitle": level_data.get("subtitle", ""),
                    "description": level_data.get("description", ""),
                    "icon": level_data.get("icon", "◆"),
                    "accent": level_data.get("accent", "#44b78b"),
                    "order": level_data.get("order", 0),
                },
            )

            for lesson_order, item in enumerate(module["lessons"], start=1):
                lesson, _ = Lesson.objects.update_or_create(
                    slug=item["slug"],
                    defaults={
                        "level": level,
                        "title": item["title"],
                        "summary": item.get("summary", ""),
                        "order": lesson_order,
                        "minutes": item.get("minutes", 10),
                        "theory": item["theory"],
                        "quiz": item.get("quiz", []),
                    },
                )
                lessons_count += 1

                for task_order, task_data in enumerate(item["tasks"], start=1):
                    Task.objects.update_or_create(
                        slug=f"{item['slug']}-{task_order}",
                        defaults={
                            "lesson": lesson,
                            "title": task_data["title"],
                            "prompt": task_data["prompt"],
                            "starter": task_data.get("starter", ""),
                            "solution": task_data["solution"],
                            "checks": task_data.get("checks", []),
                            "hint": task_data.get("hint", ""),
                            "difficulty": task_data.get("difficulty", 1),
                            "order": task_order,
                        },
                    )
                    tasks_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Готово: модулей {len(LEVELS)}, уроков {lessons_count} (в контенте {TOTAL_LESSONS}), "
                f"задач {tasks_count} (в контенте {TOTAL_TASKS})."
            )
        )
