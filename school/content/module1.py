"""Модуль 1. Старт."""

from .helpers import code, contains, equals, h, lesson, note, ol, p, quiz, table, task, ul

LEVEL = {
    "slug": "start",
    "title": "Старт",
    "subtitle": "Понять, как устроен Django, и запустить первый проект",
    "description": "Знакомимся с фреймворком, готовим окружение и создаём скелет будущего сайта.",
    "icon": "◆",
    "accent": "#44b78b",
    "order": 1,
}

LESSONS = [
    lesson(
        slug="how-django-works",
        title="Как устроен Django",
        summary="MVT, «батарейки в комплекте» и путь запроса от браузера до ответа.",
        minutes=8,
        theory=[
            h("Django — это набор готовых решений"),
            p(
                "Django — веб-фреймворк на Python. Его философия называется **batteries included**: "
                "вместо того чтобы собирать проект из десятка библиотек, вы получаете маршрутизацию, "
                "работу с базой данных, шаблоны, формы, админку и защиту от типовых атак «из коробки»."
            ),
            p(
                "Django используют, когда нужен предсказуемый серверный сайт: блог, интернет-магазин, "
                "внутренний сервис, личный кабинет. Для API поверх Django часто берут Django REST Framework, "
                "но начинать всё равно стоит с ядра."
            ),
            note(
                "Django не заменяет Python и HTML. Наоборот: чем увереннее вы пишете на Python и понимаете "
                "разметку, тем проще будет читать код фреймворка.",
                tone="tip",
            ),
            h("Три слоя: Model, View, Template"),
            p(
                "Архитектура Django описывается аббревиатурой **MVT**. Каждый слой отвечает за свою часть работы, "
                "и они общаются друг с другом через понятные интерфейсы."
            ),
            table(
                ["Слой", "Ответственность", "Где живёт"],
                [
                    ["Model", "Описание данных и правила работы с базой", "`models.py`"],
                    ["View", "Обработка запроса и выбор сценария", "`views.py`"],
                    ["Template", "Разметка и вывод данных", "`templates/`"],
                ],
                title="Слои MVT",
            ),
            p(
                "Схема похожа на MVC, только роль контроллера берёт на себя сам Django: он разбирает URL, "
                "вызывает нужное представление и возвращает ответ. View в Django — это ближе к контроллеру, "
                "а Template — к представлению."
            ),
            code(
                """
браузер
  │  GET /posts/42/
  ▼
urls.py  ──►  views.post_detail(request, pk=42)
                   │
                   ├──►  models.Post.objects.get(pk=42)  ──►  база данных
                   │
                   ▼
             templates/post_detail.html  ──►  готовый HTML
                   │
                   ▼
                ответ 200 OK
""",
                lang="text",
                title="Путь одного запроса",
            ),
            h("Что нужно, чтобы начать"),
            ul(
                "Python 3.12 или новее и умение запускать команды в терминале.",
                "Любой редактор кода: VS Code, PyCharm или даже блокнот.",
                "Браузер и немного терпения: ошибки — нормальная часть разработки.",
            ),
            p(
                "Дальше мы создадим виртуальное окружение, установим Django, сгенерируем проект и постепенно "
                "добавим в него уроки, задачи и настоящую базу данных."
            ),
        ],
        tasks=[
            task(
                title="Расшифруйте MVT",
                prompt="Назовите три слоя архитектуры Django через запятую. Можно по-английски или по-русски.",
                solution="Model, View, Template",
                checks=[
                    equals(
                        "model, view, template",
                        "model view template",
                        "модель, представление, шаблон",
                        "модель представление шаблон",
                        fail="Нужны именно три слоя: Model, View, Template.",
                    )
                ],
                hint="Первая буква — про данные, вторая — про обработку запроса, третья — про HTML.",
                difficulty=1,
            ),
            task(
                title="Запуск сервера",
                prompt="Напишите команду, которая запускает встроенный сервер разработки Django.",
                solution="python manage.py runserver",
                checks=[
                    equals(
                        "python manage.py runserver",
                        "py manage.py runserver",
                        "python3 manage.py runserver",
                        fail="Команда начинается с python и использует manage.py.",
                    )
                ],
                hint="Это `python manage.py` и название команды runserver.",
                difficulty=1,
            ),
            task(
                title="Файл настроек",
                prompt="Как называется файл, в котором хранятся настройки проекта Django?",
                solution="settings.py",
                checks=[equals("settings.py", fail="Этот файл лежит рядом с urls.py внутри пакета проекта.")],
                hint="Его имя начинается с «settings».",
                difficulty=1,
            ),
        ],
        quiz_list=[
            quiz(
                "Что делает Django, когда получает HTTP-запрос?",
                [
                    "Сразу читает HTML-шаблон и отдаёт его",
                    "Ищет подходящий маршрут в urls.py и вызывает представление",
                    "Отправляет запрос в браузер повторно",
                ],
                1,
                "Django сопоставляет путь запроса с маршрутами и передаёт управление представлению.",
            ),
            quiz(
                "За что отвечает слой Model?",
                [
                    "За вёрстку страниц",
                    "За структуру данных и операции с базой",
                    "За настройку виртуального окружения",
                ],
                1,
                "Модели описывают таблицы и правила доступа к данным.",
            ),
        ],
    ),
    lesson(
        slug="install-and-start",
        title="Установка и первый проект",
        summary="Виртуальное окружение, установка Django, startproject и runserver.",
        minutes=10,
        theory=[
            h("Виртуальное окружение"),
            p(
                "Зависимости проектов не должны смешиваться. Для этого создают виртуальное окружение — "
                "отдельную папку с собственным Python и пакетами. Активируйте его перед каждой сессией работы."
            ),
            code(
                """
# Windows (PowerShell)
python -m venv venv
venv\\Scripts\\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
""",
                lang="bash",
                title="Создание и активация окружения",
            ),
            note(
                "В PowerShell может понадобиться разрешить запуск скриптов: "
                "`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. Это безопаснее, чем запускать всё от администратора.",
                tone="warn",
            ),
            h("Установка Django"),
            p(
                "После активации окружения установите фреймворк. Пакет называется `django`, а проверяется командой "
                "`python -m django --version`."
            ),
            code(
                """
pip install django
python -m django --version
""",
                lang="bash",
                title="Установка",
            ),
            p(
                "Для учебного проекта удобно зафиксировать версию в `requirements.txt`. Тогда окружение можно "
                "восстановить одной командой на другом компьютере."
            ),
            code("pip freeze > requirements.txt", lang="bash", title="Фиксация зависимостей"),
            h("Создание проекта"),
            p(
                "Команда `django-admin startproject` создаёт скелет проекта. Точка в конце означает «создать "
                "файлы в текущей папке», а не в новой вложенной."
            ),
            code(
                """
django-admin startproject mysite .
python manage.py runserver
""",
                lang="bash",
                title="Первый проект",
            ),
            p(
                "После запуска откройте `http://127.0.0.1:8000/`. Если видите приветственную страницу с ракетой — "
                "всё получилось. Сервер сам перезапускается при изменении Python-файлов, но после правки настроек "
                "иногда лучше остановить его и запустить снова."
            ),
            h("Что внутри"),
            code(
                """
mysite/
  settings.py      настройки проекта
  urls.py          корневая маршрутизация
  wsgi.py          вход для синхронных серверов
  asgi.py          вход для асинхронных серверов
manage.py          управляющая команда проекта
""",
                lang="text",
                title="Структура после startproject",
            ),
            note(
                "`manage.py` — тонкая обёртка, которая выставляет переменную окружения с настройками и передаёт "
                "команду Django. Поэтому почти все команды проекта запускаются через него.",
                tone="info",
            ),
        ],
        tasks=[
            task(
                title="Создайте окружение",
                prompt="Напишите команду создания виртуального окружения в папке `venv` (Windows).",
                solution="python -m venv venv",
                checks=[
                    equals(
                        "python -m venv venv",
                        "py -m venv venv",
                        "python3 -m venv venv",
                        fail="Нужна команда модуля venv с именем папки venv.",
                    )
                ],
                hint="Модуль называется `venv`, а папку принято называть так же.",
                difficulty=1,
            ),
            task(
                title="Установите Django",
                prompt="Какая команда устанавливает Django через pip?",
                solution="pip install django",
                checks=[equals("pip install django", "python -m pip install django", fail="Используйте pip и имя пакета django.")],
                hint="`pip install` плюс название пакета.",
                difficulty=1,
            ),
            task(
                title="Нестандартный порт",
                prompt="Запустите сервер разработки на порту 8080.",
                solution="python manage.py runserver 8080",
                checks=[
                    equals(
                        "python manage.py runserver 8080",
                        "py manage.py runserver 8080",
                        "python3 manage.py runserver 8080",
                        fail="Добавьте номер порта после runserver.",
                    )
                ],
                hint="Номер порта указывается сразу после `runserver`.",
                difficulty=2,
            ),
        ],
        quiz_list=[
            quiz(
                "Зачем создавать виртуальное окружение?",
                [
                    "Чтобы Django работал быстрее",
                    "Чтобы зависимости проекта не смешивались с системными",
                    "Чтобы автоматически включить базу данных",
                ],
                1,
                "Окружение изолирует пакеты конкретного проекта.",
            ),
            quiz(
                "Что означает точка в `django-admin startproject mysite .`?",
                [
                    "Проект создаётся в текущей папке",
                    "Создаётся только один файл",
                    "Проект будет доступен в интернете",
                ],
                0,
                "Без точки появилась бы вложенная папка mysite.",
            ),
        ],
    ),
    lesson(
        slug="apps-and-settings",
        title="Приложения и настройки",
        summary="startapp, INSTALLED_APPS, структура приложения и базовые настройки проекта.",
        minutes=10,
        theory=[
            h("Проект и приложение"),
            p(
                "Проект — это контейнер всего сайта: настройки, корневые URL, база. Приложение — самостоятельный "
                "модуль внутри проекта: блог, каталог, личный кабинет. Одно приложение можно переиспользовать "
                "в разных проектах."
            ),
            code(
                """
python manage.py startapp catalog
""",
                lang="bash",
                title="Создание приложения",
            ),
            code(
                """
catalog/
  models.py       модели данных
  views.py        представления
  admin.py        настройка админки
  apps.py         конфигурация приложения
  tests.py        тесты
  migrations/     миграции базы
""",
                lang="text",
                title="Структура приложения",
            ),
            h("Регистрация приложения"),
            p(
                "Django не увидит приложение, пока его не добавят в `INSTALLED_APPS`. Это делается в файле "
                "настроек проекта. Строка — это путь к конфигурации приложения."
            ),
            code(
                """
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "catalog",
]
""",
                lang="python",
                title="mysite/settings.py",
            ),
            note(
                "Можно указывать и `catalog.apps.CatalogConfig`. Такой вариант чуть явнее и нужен, если "
                "у приложения нестандартное имя класса конфигурации.",
                tone="tip",
            ),
            h("Настройки, с которыми вы будете работать"),
            table(
                ["Параметр", "Смысл"],
                [
                    ["`BASE_DIR`", "Корневая папка проекта, от неё строят все пути"],
                    ["`SECRET_KEY`", "Секрет для подписи cookie и токенов; в продакшене только из окружения"],
                    ["`DEBUG`", "Режим разработки с подробными ошибками; на сервере должен быть `False`"],
                    ["`ALLOWED_HOSTS`", "Домены, на которых разрешено обслуживать сайт"],
                    ["`INSTALLED_APPS`", "Список подключённых приложений"],
                    ["`DATABASES`", "Параметры подключения к базе данных"],
                    ["`LANGUAGE_CODE`", "Язык интерфейса и формат дат"],
                ],
                title="Минимум для старта",
            ),
            p(
                "Проверить, что проект собран без ошибок, можно командой `python manage.py check`. Она не запускает "
                "сервер, но проверяет настройки и подключённые приложения."
            ),
            h("Первый маршрут: анонс"),
            p(
                "В корневом `urls.py` маршруты подключают через `include`. Это позволяет приложению держать свои "
                "адреса рядом с кодом."
            ),
            code(
                """
# mysite/urls.py
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("catalog.urls")),
]
""",
                lang="python",
                title="Корневая маршрутизация",
            ),
            p(
                "Файла `catalog/urls.py` после `startapp` ещё нет — его создают вручную. Подробно маршрутизацию "
                "разберём в следующем модуле."
            ),
        ],
        tasks=[
            task(
                title="Создайте приложение",
                prompt="Создайте приложение с именем `catalog`.",
                solution="python manage.py startapp catalog",
                checks=[
                    equals(
                        "python manage.py startapp catalog",
                        "py manage.py startapp catalog",
                        "python3 manage.py startapp catalog",
                        fail="Нужна команда startapp с именем catalog.",
                    )
                ],
                hint="Команда: `startapp`.",
                difficulty=1,
            ),
            task(
                title="Где регистрируются приложения?",
                prompt="В каком файле нужно добавить приложение в `INSTALLED_APPS`?",
                solution="settings.py",
                checks=[equals("settings.py", "mysite/settings.py", "djangoschool/settings.py", fail="Это файл настроек проекта.")],
                hint="Тот же файл, где лежат `DEBUG` и `DATABASES`.",
                difficulty=1,
            ),
            task(
                title="Проверка проекта",
                prompt="Запустите встроенную проверку настроек и приложений без запуска сервера.",
                solution="python manage.py check",
                checks=[
                    equals(
                        "python manage.py check",
                        "py manage.py check",
                        "python3 manage.py check",
                        fail="Используйте manage.py и команду check.",
                    )
                ],
                hint="Команда называется `check`.",
                difficulty=1,
            ),
        ],
        quiz_list=[
            quiz(
                "Чем приложение отличается от проекта?",
                [
                    "Приложение — переиспользуемый модуль, проект — контейнер сайта",
                    "Это одно и то же",
                    "Проект создаётся внутри приложения",
                ],
                0,
                "В одном проекте может быть много приложений.",
            ),
            quiz(
                "Что произойдёт, если не добавить приложение в INSTALLED_APPS?",
                [
                    "Django не увидит его модели и шаблоны в общем механизме проекта",
                    "Сервер не запустится",
                    "Python удалит папку приложения",
                ],
                0,
                "Регистрация в INSTALLED_APPS подключает приложение к проекту.",
            ),
        ],
    ),
]
