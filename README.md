# Конспект — Django, React, Next.js, SQL

Один простой сайт для себя: короткие уроки по четырём темам и задачи без ввода
ответа. Без регистрации, прогресса и базы данных для контента — всё лежит в
файлах проекта.

Темы — отдельные вкладки в шапке:

- **Django** — модели, ORM, формы, CBV и деплой;
- **React** — компоненты, состояние, эффекты и контекст;
- **Next.js** — App Router, данные, Server Actions и деплой;
- **SQL** — SELECT, JOIN, агрегаты и изменение данных;
- **Задачи** — общий список всех задач.

## Что есть

- 10 модулей, 39 уроков, 117 задач.
- Теория с примерами и задачи: на странице только условие.
- Блок «Проверь себя»: вопросы с ответами, скрытыми под спойлером.
- Четыре вкладки-темы и общий список задач.
- Адаптивная вёрстка, системные шрифты, без лишних зависимостей.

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
powershell -ExecutionPolicy Bypass -File venv\Scripts\Activate.ps1
```

## Запуск одной командой (Windows)

Можно не выполнять шаги вручную:

```powershell
.\start.ps1
```

Или двойным кликом по `start.bat` — он запустит PowerShell с нужной политикой.

Скрипт:

1. проверяет последнюю версию в GitHub (`git fetch`);
2. скачивает обновление через `git pull --ff-only`, если локальных изменений нет;
3. создаёт `venv`, если его нет;
4. ставит зависимости, когда менялся `requirements.txt`;
5. применяет миграции и запускает сервер;
6. открывает браузер.

Параметры:

```powershell
.\start.ps1 -Port 8080     # другой порт
.\start.ps1 -NoUpdate      # не проверять GitHub
.\start.ps1 -NoBrowser     # не открывать браузер
.\start.ps1 -CheckOnly     # только проверить и скачать обновление
```

Если в проекте есть незакоммиченные изменения, автообновление пропускается,
чтобы ничего не потерять. Сначала закоммитьте их или выполните `git stash`.

## Страницы

- `/` — вкладка Django;
- `/react/` — вкладка React;
- `/next/` — вкладка Next.js;
- `/sql/` — вкладка SQL;
- `/practice/` — все задачи;
- `/lesson/<slug>/` — страница урока.

## Как править контент

Django-уроки лежат в `school/content/module1.py … module4.py`.

React и Next.js — в `school/content/react_next.json`. Это массив модулей:
уровень + уроки + блоки теории + задачи.

SQL — в `school/content/sql_guide.py` (обычные Python-словари, как у Django).

```json
{
  "level": {
    "slug": "react-basics",
    "title": "React: основы",
    "track": "React",
    "order": 1
  },
  "lessons": [
    {
      "slug": "my-lesson",
      "title": "Мой урок",
      "summary": "Короткое описание",
      "minutes": 10,
      "theory": [
        { "type": "h", "text": "Заголовок" },
        { "type": "p", "text": "Текст с `кодом` и **выделением**." },
        { "type": "code", "lang": "tsx", "title": "Пример", "code": "..." }
      ],
      "tasks": [
        { "title": "Задача", "prompt": "Что делает `useState`?", "difficulty": 1 }
      ]
    }
  ]
}
```

Поддерживаемые блоки: `h`, `p`, `code`, `note`, `ul`, `ol`, `table`, `quote`.
Если у урока заполнено поле `quiz`, на странице появится блок «Проверь себя» с ответами под спойлером.
После правки перезапустите сервер.

## Тесты

```bash
python manage.py test
```

## Структура

```
djangoschool/            настройки проекта
school/
  content/               уроки: Django-модули, react_next.json, sql_guide.py
  static/school/         CSS
  templates/school/      шаблоны
  render.py              рендер теории
  views.py, urls.py
```
