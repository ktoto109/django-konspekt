"""Сборка учебной программы из модулей."""

from . import module1, module2, module3, module4

MODULES = [module1, module2, module3, module4]

LEVELS = [{"level": module.LEVEL, "lessons": module.LESSONS} for module in MODULES]

TOTAL_LESSONS = sum(len(module["lessons"]) for module in LEVELS)
TOTAL_TASKS = sum(len(item["tasks"]) for module in LEVELS for item in module["lessons"])
TOTAL_MINUTES = sum(item["minutes"] for module in LEVELS for item in module["lessons"])
