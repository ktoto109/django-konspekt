"""Проверка ответов к практическим задачам.

Проверки описаны в контенте декларативно:
* equals — сравнение с эталоном после нормализации;
* contains — обязательные фрагменты;
* regex — регулярное выражение;
* not_contains — запрещённые фрагменты.

Задачи учебные, поэтому проверки терпимы к пробелам и кавычкам,
но требуют ключевых элементов ответа.
"""

import re

QUOTES = str.maketrans(
    {
        '"': "'",
        "“": "'",
        "”": "'",
        "„": "'",
        "‘": "'",
        "’": "'",
        "«": "'",
        "»": "'",
    }
)


def strip_fences(text):
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines)
    return text.strip()


def normalize(text):
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = text.translate(QUOTES)
    text = re.sub(r"[ \t]+", " ", text)
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    return text.strip()


def loose(text):
    """Нормализация для сравнения: регистр, пробелы, кавычки, пунктуация."""
    text = normalize(text).lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s*([(),:\[\]{}=])\s*", r"\1", text)
    text = re.sub(r",\s*([)\]}])", r"\1", text)
    text = re.sub(r"\s*;\s*$", "", text)
    return text.strip()


def _flex(token):
    words = normalize(token).lower().split()
    return r"\s+".join(re.escape(word) for word in words)


def _field(task, name, default=None):
    if isinstance(task, dict):
        return task.get(name, default)
    return getattr(task, name, default)


def evaluate(task, answer):
    """Возвращает (успех, сообщение)."""
    answer = strip_fences(answer or "")
    if not answer.strip():
        return False, "Сначала напиши ответ."

    checks = _field(task, "checks") or []
    if not checks:
        return loose(answer) == loose(_field(task, "solution", "")), "Сверься с эталонным решением."

    haystack = normalize(answer).lower()
    for check in checks:
        kind = check.get("type")
        fail = check.get("fail") or "Ответ пока не подходит."

        if kind == "equals":
            accepted = check.get("accept", [])
            if loose(answer) not in {loose(value) for value in accepted}:
                return False, fail

        elif kind == "contains":
            for token in check.get("tokens", []):
                if not re.search(_flex(token), haystack, re.IGNORECASE):
                    return False, fail

        elif kind == "not_contains":
            for token in check.get("tokens", []):
                if re.search(_flex(token), haystack, re.IGNORECASE):
                    return False, fail

        elif kind == "regex":
            try:
                if not re.search(check.get("pattern", ""), normalize(answer), re.IGNORECASE | re.DOTALL):
                    return False, fail
            except re.error:
                continue

    return True, "Верно! Задача засчитана."
