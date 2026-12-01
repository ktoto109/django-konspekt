# Django — личный конспект

Простой сайт для себя: короткие уроки по Django и задачи с проверкой ответов.
Без регистрации, прогресса и базы данных для контента — всё лежит в Python-файлах.

## Что есть

- 4 модуля, 15 уроков, 45 задач.
- Теория с примерами, подсказками и эталонными решениями.
- Проверка ответа на сервере: терпима к пробелам и кавычкам, но смотрит на ключевые части кода.
- Две страницы: список уроков и список всех задач. Плюс страница урока.

## Запуск

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Открыть: http://127.0.0.1:8000/

## Как править контент

Уроки лежат в `school/content/module1.py … module4.py`.
Каждый урок — это словарь с блоками теории, задачами и проверками.

```python
from .helpers import h, p, code, lesson, task, equals

lesson(
    slug="my-lesson",
    title="Мой урок",
    summary="Короткое описание",
    minutes=10,
    theory=[
        h("Заголовок"),
        p("Текст с `кодом` и **выделением**."),
        code("print('hello')", title="Пример"),
    ],
    tasks=[
        task(
            title="Задача",
            prompt="Что выведет `print(2 + 2)`?",
            solution="4",
            checks=[equals("4")],
            hint="Сложите числа.",
        ),
    ],
    quiz_list=[],
)
```

После правки просто перезапустите сервер — база не нужна.

Доступные проверки: `equals`, `contains`, `regex`, `not_contains`.
Блоки: `h`, `p`, `code`, `note`, `ul`, `ol`, `table`, `quote`.

## Тесты

```bash
python manage.py test
```

## Структура

```
djangoschool/            настройки проекта
school/
  content/               уроки и задачи
  static/school/         CSS и JS
  templates/school/      шаблоны
  checks.py              проверка ответов
  render.py              рендер теории
  views.py, urls.py
```
