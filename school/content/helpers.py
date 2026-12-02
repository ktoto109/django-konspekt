"""Хелперы для описания учебного контента.

Каждый урок — это список блоков: словари с полем ``type``.
Здесь же лежат короткие конструкторы, чтобы контент читался как текст.
"""


def h(text):
    return {"type": "h", "text": text}


def p(text):
    return {"type": "p", "text": text}


def code(src, lang="python", title=""):
    return {"type": "code", "code": src.strip("\n"), "lang": lang, "title": title}


def note(text, tone="info", title=""):
    return {"type": "note", "text": text, "tone": tone, "title": title}


def ul(*items):
    return {"type": "ul", "items": list(items)}


def ol(*items):
    return {"type": "ol", "items": list(items)}


def table(head, rows, title=""):
    return {"type": "table", "head": list(head), "rows": [list(r) for r in rows], "title": title}


def quote(text, author=""):
    return {"type": "quote", "text": text, "author": author}


def task(title, prompt, solution, checks, hint="", starter="", difficulty=1):
    return {
        "title": title,
        "prompt": prompt,
        "solution": solution.strip("\n"),
        "checks": checks,
        "hint": hint,
        "starter": starter.strip("\n"),
        "difficulty": difficulty,
    }


def equals(*answers, fail="Ответ отличается от эталона."):
    return {"type": "equals", "accept": list(answers), "fail": fail}


def contains(*tokens, fail="В ответе не хватает важной части."):
    return {"type": "contains", "tokens": list(tokens), "fail": fail}


def regex(pattern, fail="Ответ не похож на ожидаемый."):
    return {"type": "regex", "pattern": pattern, "fail": fail}


def not_contains(*tokens, fail="В ответе есть лишнее."):
    return {"type": "not_contains", "tokens": list(tokens), "fail": fail}


def quiz(question, options, answer, explain=""):
    return {"q": question, "options": list(options), "answer": answer, "explain": explain}


def lesson(slug, title, summary, minutes, theory, tasks, quiz_list=None, icon=""):
    return {
        "slug": slug,
        "title": title,
        "summary": summary,
        "minutes": minutes,
        "icon": icon,
        "theory": theory,
        "tasks": tasks,
        "quiz": quiz_list or [],
    }
