from django import template

from school.render import inline

register = template.Library()


@register.filter
def inline_md(value):
    """Мини-разметка для условий задач и подсказок."""
    return inline(value)


@register.filter
def difficulty_dots(value):
    try:
        level = max(1, min(3, int(value)))
    except (TypeError, ValueError):
        level = 1
    return "●" * level + "○" * (3 - level)


@register.filter
def percent_of(part, total):
    try:
        part = int(part)
        total = int(total)
    except (TypeError, ValueError):
        return 0
    return round(part * 100 / total) if total else 0


@register.filter
def ru_plural(value, variants):
    """Русская форма множественного числа: 'урок,урока,уроков'."""
    forms = [item.strip() for item in str(variants).split(",")]
    if len(forms) != 3:
        return forms[0] if forms else ""
    try:
        number = abs(int(value))
    except (TypeError, ValueError):
        return forms[2]
    if number % 10 == 1 and number % 100 != 11:
        return forms[0]
    if 2 <= number % 10 <= 4 and not 12 <= number % 100 <= 14:
        return forms[1]
    return forms[2]
