# Django — личный конспект

Простой сайт для себя: короткие уроки по Django и задачи.
Без регистрации, прогресса и базы данных для контента — всё лежит в Python-файлах.

## Что есть

- 4 модуля, 15 уроков, 45 задач.
- Теория с примерами и задачи: на странице только условие, без ввода ответа.
- Две страницы: список уроков и список всех задач. Плюс страница урока.

## Установка

Понадобится Python 3.10+ (проверено на 3.12) и git.
Репозиторий приватный, поэтому нужен доступ к аккаунту GitHub, на котором он создан.

### 1. Клонировать проект

```bash
git clone https://github.com/ktoto109/django-konspekt.git
cd django-konspekt
```

### 2. Создать виртуальное окружение и поставить зависимости

Windows (PowerShell):

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Подготовить базу и запустить

```bash
python manage.py migrate
python manage.py runserver
```

Открыть: http://127.0.0.1:8000/

Если PowerShell не даёт активировать окружение:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Как править контент

Уроки лежат в `school/content/module1.py … module4.py`.
Каждый урок — это словарь с блоками теории и задачами.

```python
from .helpers import h, p, code, lesson, task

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
            checks=[],
            hint="Сложите числа.",
        ),
    ],
    quiz_list=[],
)
```

После правки просто перезапустите сервер — база не нужна.

Поля `solution`, `hint` и `checks` остались в данных от прошлых версий, но на сайте показывается только условие задачи.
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
  static/school/         CSS
  templates/school/      шаблоны
  render.py              рендер теории
  views.py, urls.py
```
