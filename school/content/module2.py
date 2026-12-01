"""Модуль 2. Ядро Django: маршруты, представления, шаблоны, статика."""

from .helpers import code, equals, h, lesson, note, ol, p, quiz, regex, table, task, ul

LEVEL = {
    "slug": "core",
    "title": "Ядро Django",
    "subtitle": "Маршруты, представления, шаблоны и статические файлы",
    "description": "Собираем страницы сайта: учим Django понимать адреса, готовить данные и отрисовывать HTML.",
    "icon": "◈",
    "accent": "#3f8cff",
    "order": 2,
}

LESSONS = [
    lesson(
        slug="urls",
        title="Маршрутизация URL",
        summary="path, конвертеры, include, имена маршрутов и reverse.",
        minutes=12,
        theory=[
            h("Маршрут — это пара «адрес → представление»"),
            p(
                "Django получает путь из адресной строки и ищет первое совпадение в списке `urlpatterns`. "
                "Совпадение указывает на представление — функцию или класс, который вернёт ответ."
            ),
            code(
                """
# catalog/urls.py
from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.index, name="index"),
    path("about/", views.about, name="about"),
    path("post/<int:pk>/", views.post_detail, name="post_detail"),
]
""",
                lang="python",
                title="Маршруты приложения",
            ),
            p(
                "Обратите внимание на `app_name`. Он создаёт пространство имён: полное имя маршрута станет "
                "`catalog:about`. Это спасает, когда в проекте несколько приложений с маршрутом `index`."
            ),
            code(
                """
# mysite/urls.py
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("catalog/", include("catalog.urls")),
]
""",
                lang="python",
                title="Подключение приложения",
            ),
            h("Конвертеры пути"),
            p(
                "Участки в угловых скобках — это переменные. Конвертер проверяет формат и передаёт значение "
                "в представление как именованный аргумент."
            ),
            table(
                ["Запись", "Что принимает", "Пример"],
                [
                    ["`<int:pk>`", "Целое неотрицательное число", "`/post/42/`"],
                    ["`<str:slug>`", "Любая строка без `/`", "`/tag/python/`"],
                    ["`<slug:slug>`", "Буквы, цифры, дефис и подчёркивание", "`/post/hello-world/`"],
                    ["`<uuid:id>`", "UUID", "`/order/550e8400-.../`"],
                    ["`<path:rest>`", "Строка вместе со слешами", "`/files/docs/report.pdf`"],
                ],
                title="Встроенные конвертеры",
            ),
            note(
                "По умолчанию Django требует слеш в конце адреса. Запрос `/about` без слеша при включённом "
                "`APPEND_SLASH` будет перенаправлен на `/about/`. Не смешивайте два стиля в одном проекте.",
                tone="info",
            ),
            h("Имена вместо жёстких адресов"),
            p(
                "Если поменять URL, все ссылки, записанные строками, сломаются. Поэтому маршрутам дают имена, "
                "а ссылки строят через `reverse` в коде и `{% url %}` в шаблонах."
            ),
            code(
                """
from django.urls import reverse

reverse("catalog:about")          # '/catalog/about/'
reverse("catalog:post_detail", args=[42])  # '/catalog/post/42/'
""",
                lang="python",
                title="reverse",
            ),
            code(
                """
<a href="{% url 'catalog:post_detail' pk=post.pk %}">{{ post.title }}</a>
""",
                lang="html",
                title="Ссылка в шаблоне",
            ),
            h("Порядок имеет значение"),
            p(
                "Маршруты проверяются сверху вниз, поэтому общий шаблон вроде `<str:slug>/` может перехватить "
                "адрес, предназначенный другому маршруту. Ставьте более конкретные пути выше."
            ),
            ol(
                "Создайте `urls.py` внутри приложения и объявите `urlpatterns`.",
                "Опишите маршруты с понятными именами.",
                "Подключите файл через `include` в корневом `urls.py`.",
                "Проверьте адреса в браузере и через `python manage.py check`.",
            ),
        ],
        tasks=[
            task(
                title="Страница «О сайте»",
                prompt=(
                    "Добавьте в `urlpatterns` маршрут `about/` для представления `views.about` "
                    "с именем `about`."
                ),
                solution='path("about/", views.about, name="about")',
                checks=[
                    regex(
                        r"path\(\s*['\"]about/['\"]\s*,\s*views\.about\s*,\s*name\s*=\s*['\"]about['\"]\s*\)",
                        fail="Нужен вызов path('about/', views.about, name='about').",
                    )
                ],
                hint="Порядок аргументов: путь, представление, затем name=.",
                difficulty=1,
            ),
            task(
                title="Динамический адрес",
                prompt=(
                    "Создайте маршрут `post/<int:pk>/`, который передаёт число в `views.post_detail`."
                ),
                solution='path("post/<int:pk>/", views.post_detail)',
                checks=[
                    regex(
                        r"path\(\s*['\"]post/<int:pk>/['\"]\s*,\s*views\.post_detail\s*\)",
                        fail="Используйте конвертер <int:pk> и представление views.post_detail.",
                    )
                ],
                hint="Участок с конвертером пишется внутри строки пути.",
                difficulty=2,
            ),
            task(
                title="Ссылка через имя",
                prompt=(
                    "Получите адрес маршрута с именем `catalog:about` средствами Python (без шаблона). "
                    "Запишите только вызов функции."
                ),
                solution='reverse("catalog:about")',
                checks=[
                    equals(
                        "reverse('catalog:about')",
                        "reverse('about')",
                        fail="Используйте reverse и имя маршрута.",
                    )
                ],
                hint="Функция живёт в `django.urls`.",
                difficulty=2,
            ),
        ],
        quiz_list=[
            quiz(
                "Зачем маршрутам дают параметр name?",
                [
                    "Чтобы строить ссылки по имени и не зависеть от текста URL",
                    "Чтобы Django кэшировал страницу",
                    "Чтобы маршрут работал только для авторизованных",
                ],
                0,
                "Имена используются в reverse и теге {% url %}.",
            ),
            quiz(
                "Какой конвертер подойдёт для целого идентификатора?",
                ["`<str:pk>`", "`<int:pk>`", "`<path:pk>`"],
                1,
                "int принимает целое число.",
            ),
        ],
    ),
    lesson(
        slug="views",
        title="Представления и ответы",
        summary="request, HttpResponse, JsonResponse, redirect, query-параметры и 404.",
        minutes=12,
        theory=[
            h("Функция, которая возвращает ответ"),
            p(
                "Представление получает объект `request` и обязано вернуть объект ответа. Это может быть HTML, "
                "JSON, редирект или ошибка. Любой другой результат приведёт к исключению."
            ),
            code(
                """
# catalog/views.py
from django.http import HttpResponse

def index(request):
    return HttpResponse("<h1>Каталог</h1>")
""",
                lang="python",
                title="Простейшее представление",
            ),
            note(
                "HTML в Python-строке — это быстро для примера, но плохо для реального проекта. Чуть позже "
                "мы вынесем разметку в шаблоны.",
                tone="warn",
            ),
            h("Объект request"),
            p(
                "`request` знает о методе, заголовках, cookie, сессии и параметрах. Данные из адресной строки "
                "лежат в `request.GET`, данные формы — в `request.POST`."
            ),
            code(
                """
def search(request):
    query = request.GET.get("q", "").strip()
    page = request.GET.get("page", "1")
    return HttpResponse(f"Ищем: {query}, страница {page}")
""",
                lang="python",
                title="Query-параметры",
            ),
            p(
                "Для `/search/?q=django&page=2` представление получит `q='django'` и `page='2'`. Все значения "
                "из строки запроса — строки, поэтому числа приводите к `int` самостоятельно."
            ),
            h("JSON и редирект"),
            code(
                """
from django.http import JsonResponse
from django.shortcuts import redirect

def status(request):
    return JsonResponse({"status": "ok", "version": 1})

def old_page(request):
    return redirect("catalog:index")
""",
                lang="python",
                title="Другие виды ответов",
            ),
            p(
                "`redirect` вернёт ответ 302 с заголовком `Location`. Можно передать имя маршрута, URL или "
                "объект модели — Django сам построит адрес."
            ),
            h("Проверка метода"),
            p(
                "Форма должна менять данные только через POST. Если пришёл GET, аккуратно верните 405 "
                "или редирект. В учебном коде часто проверяют `if request.method == \"POST\":`."
            ),
            code(
                """
from django.views.decorators.http import require_POST

@require_POST
def subscribe(request):
    email = request.POST.get("email")
    return JsonResponse({"email": email})
""",
                lang="python",
                title="Только POST",
            ),
            h("Когда объекта нет"),
            p(
                "Ручной `try/except` быстро надоедает. `get_object_or_404` найдёт запись или вернёт красивую "
                "страницу 404, не раскрывая лишнего."
            ),
            code(
                """
from django.shortcuts import get_object_or_404, render
from .models import Post

def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, "catalog/post_detail.html", {"post": post})
""",
                lang="python",
                title="404 в одну строку",
            ),
            note(
                "Возвращайте 404, а не 200 с текстом «не найдено»: поисковики и клиенты должны понимать "
                "реальный статус ответа.",
                tone="good",
            ),
        ],
        tasks=[
            task(
                title="Ответ в JSON",
                prompt="Верните из представления JSON-объект `{'status': 'ok'}`.",
                solution="return JsonResponse({'status': 'ok'})",
                checks=[
                    regex(
                        r"JsonResponse\(\s*\{\s*['\"]status['\"]\s*:\s*['\"]ok['\"]\s*\}\s*\)",
                        fail="Создайте JsonResponse со словарём, где ключ status равен ok.",
                    )
                ],
                hint="Импортировать JsonResponse не нужно — напишите сам вызов.",
                difficulty=1,
            ),
            task(
                title="Перенаправление",
                prompt="Верните редирект на маршрут с именем `home`.",
                solution="return redirect('home')",
                checks=[
                    regex(
                        r"redirect\(\s*['\"]home['\"]\s*\)",
                        fail="Используйте redirect и имя маршрута home.",
                    )
                ],
                hint="Функция `redirect` принимает имя маршрута строкой.",
                difficulty=1,
            ),
            task(
                title="Параметр q",
                prompt=(
                    "Получите из GET-параметров значение `q`. Если его нет, результатом должна быть пустая строка. "
                    "Запишите только выражение."
                ),
                solution="request.GET.get('q', '')",
                checks=[
                    regex(
                        r"request\.GET\.get\(\s*['\"]q['\"]\s*,\s*['\"]{2}\s*\)",
                        fail="Используйте request.GET.get('q', '').",
                    )
                ],
                hint="У QueryDict есть метод get со значением по умолчанию.",
                difficulty=2,
            ),
        ],
        quiz_list=[
            quiz(
                "Что обязательно вернуть из представления?",
                ["Объект ответа: HttpResponse, JsonResponse, redirect и т. п.", "Строку HTML", "Словарь"],
                0,
                "Django ожидает HttpResponseBase и его наследников.",
            ),
            quiz(
                "Где искать параметры адресной строки?",
                ["`request.POST`", "`request.GET`", "`request.COOKIES`"],
                1,
                "GET — словарь параметров строки запроса.",
            ),
            quiz(
                "Что сделает get_object_or_404 при отсутствии записи?",
                ["Вернёт None", "Выбросит Http404 и страницу 404", "Создаст запись"],
                1,
                "Функция выбрасывает Http404, которую обрабатывает Django.",
            ),
        ],
    ),
    lesson(
        slug="templates",
        title="Шаблоны Django",
        summary="render, переменные, фильтры, циклы, наследование и автоэкранирование.",
        minutes=14,
        theory=[
            h("Отделяем разметку от логики"),
            p(
                "Шаблон — это HTML с переменными и тегами Django Template Language. Представление готовит "
                "данные (контекст) и передаёт их в шаблон через `render`."
            ),
            code(
                """
from django.shortcuts import render

def post_list(request):
    posts = Post.objects.all()
    return render(request, "catalog/post_list.html", {"posts": posts, "title": "Блог"})
""",
                lang="python",
                title="Контекст",
            ),
            code(
                """
<h1>{{ title }}</h1>
{% for post in posts %}
  <article>
    <h2>{{ post.title }}</h2>
    <p>{{ post.created_at|date:"d.m.Y" }}</p>
  </article>
{% empty %}
  <p>Пока нет ни одной статьи.</p>
{% endfor %}
""",
                lang="html",
                title="catalog/post_list.html",
            ),
            p(
                "Точка в `{{ post.title }}` работает как универсальный доступ: сначала словарь, затем атрибут, "
                "затем метод без аргументов. Если значения нет, Django молча выведет пустую строку."
            ),
            h("Фильтры"),
            table(
                ["Фильтр", "Что делает", "Пример"],
                [
                    ["`date`", "Форматирует дату", "`{{ post.created_at|date:\"d.m.Y\" }}`"],
                    ["`length`", "Длина коллекции или строки", "`{{ posts|length }}`"],
                    ["`default`", "Подставляет значение, если пусто", "`{{ name|default:\"Гость\" }}`"],
                    ["`truncatechars`", "Обрезает текст", "`{{ text|truncatechars:80 }}`"],
                    ["`safe`", "Отключает экранирование", "`{{ html|safe }}`"],
                ],
                title="Частые фильтры",
            ),
            note(
                "`|safe` — это доверие к данным. Никогда не применяйте его к пользовательскому вводу: "
                "так открывается XSS. По умолчанию Django экранирует HTML, и это правильно.",
                tone="danger",
            ),
            h("Теги if, for и url"),
            code(
                """
{% if user.is_authenticated %}
  <p>Привет, {{ user.username }}!</p>
{% else %}
  <a href="{% url 'login' %}">Войти</a>
{% endif %}

<ul>
{% for tag in tags %}
  <li>{{ forloop.counter }}. {{ tag.name }}</li>
{% empty %}
  <li>Тегов нет</li>
{% endfor %}
</ul>
""",
                lang="html",
                title="Условия и циклы",
            ),
            p(
                "Внутри цикла доступен `forloop`: `counter`, `counter0`, `first`, `last`, `revcounter`. "
                "Это удобно для нумерации и оформления первого элемента."
            ),
            h("Наследование шаблонов"),
            p(
                "Базовый шаблон содержит общую рамку и блоки. Дочерние шаблоны расширяют его и заполняют только "
                "нужные блоки. Так меню и подвал не дублируются на каждой странице."
            ),
            code(
                """
{# templates/base.html #}
<!doctype html>
<html lang="ru">
<head><meta charset="utf-8"><title>{% block title %}Сайт{% endblock %}</title></head>
<body>
  <header>{% include "partials/nav.html" %}</header>
  <main>{% block content %}{% endblock %}</main>
</body>
</html>
""",
                lang="html",
                title="base.html",
            ),
            code(
                """
{% extends "base.html" %}

{% block title %}Блог{% endblock %}

{% block content %}
  <h1>Блог</h1>
  {% include "partials/post_card.html" with post=post %}
{% endblock %}
""",
                lang="html",
                title="Дочерний шаблон",
            ),
            note(
                "`{% extends %}` должен быть первой содержательной конструкцией шаблона. Всё, что стоит до него, "
                "не попадёт в вывод.",
                tone="warn",
            ),
            h("Комментарии"),
            p(
                "`{# однострочный #}` не выводится в HTML. Для больших кусков используют `{% comment %}...{% endcomment %}`. "
                "Обычный `<!-- -->` останется в исходнике страницы."
            ),
        ],
        tasks=[
            task(
                title="Цикл по списку",
                prompt=(
                    "Выведите каждый элемент списка `items` в отдельном `<li>`. Используйте цикл шаблона "
                    "`{% for %}` и переменную `item`."
                ),
                solution="""{% for item in items %}
  <li>{{ item }}</li>
{% endfor %}""",
                checks=[
                    regex(
                        r"\{%\s*for\s+item\s+in\s+items\s*%\}\s*<li>\s*\{\{\s*item\s*\}\}\s*</li>\s*\{%\s*endfor\s*%\}",
                        fail="Нужен цикл for item in items и <li>{{ item }}</li> внутри.",
                    )
                ],
                hint="Цикл открывается тегом for и закрывается endfor.",
                difficulty=1,
            ),
            task(
                title="Вывод поля",
                prompt="Выведите заголовок статьи, которая лежит в переменной `post`.",
                solution="{{ post.title }}",
                checks=[
                    regex(
                        r"\{\{\s*post\.title\s*\}\}",
                        fail="Обратитесь к полю через точку: post.title.",
                    )
                ],
                hint="Двойные фигурные скобки и точечная запись.",
                difficulty=1,
            ),
            task(
                title="Наследование",
                prompt="Каким тегом дочерний шаблон подключает базовый? Напишите только название тега без скобок.",
                solution="extends",
                checks=[
                    equals("extends", "{% extends %}", "{% extends 'base.html' %}", fail="Это тег extends.")
                ],
                hint="Он стоит в самом начале дочернего шаблона.",
                difficulty=1,
            ),
        ],
        quiz_list=[
            quiz(
                "Что выведет `{{ missing }}`, если переменной нет в контексте?",
                ["Ошибку", "Пустую строку", "None"],
                1,
                "Django по умолчанию не падает на отсутствующей переменной.",
            ),
            quiz(
                "Зачем нужен тег `{% extends %}`?",
                [
                    "Чтобы наследовать общую рамку базового шаблона",
                    "Чтобы продлить время жизни cookie",
                    "Чтобы подключить CSS-файл",
                ],
                0,
                "Дочерний шаблон заполняет блоки базового.",
            ),
            quiz(
                "Когда `|safe` опасен?",
                [
                    "Когда данные пришли от пользователя",
                    "Когда данных слишком много",
                    "Когда используется SQLite",
                ],
                0,
                "Пользовательский HTML без экранирования открывает XSS.",
            ),
        ],
    ),
    lesson(
        slug="static-and-media",
        title="Статика и медиа",
        summary="CSS, JS и картинки: {% static %}, STATICFILES_DIRS, collectstatic и MEDIA_ROOT.",
        minutes=10,
        theory=[
            h("Два вида файлов"),
            p(
                "**Статика** — файлы сайта: CSS, JavaScript, шрифты, логотип. Их готовит разработчик. "
                "**Медиа** — файлы, которые загружают пользователи: аватары, фотографии товаров."
            ),
            table(
                ["", "Статика", "Медиа"],
                [
                    ["Кто создаёт", "Разработчик", "Пользователь"],
                    ["Настройки", "`STATIC_URL`, `STATICFILES_DIRS`", "`MEDIA_URL`, `MEDIA_ROOT`"],
                    ["Сборка", "`collectstatic`", "Обычно не нужна"],
                ],
                title="Разница",
            ),
            h("Где Django ищет статику"),
            p(
                "В режиме разработки Django собирает файлы из папок `static/` каждого приложения и из общих "
                "директорий, указанных в `STATICFILES_DIRS`."
            ),
            code(
                """
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
""",
                lang="python",
                title="settings.py",
            ),
            p(
                "Структура может быть такой: `static/css/style.css`, `static/js/app.js`, `static/img/logo.svg`. "
                "В HTML путь к файлу не пишут руками — используют тег `static`."
            ),
            code(
                """
{% load static %}
<link rel="stylesheet" href="{% static 'css/style.css' %}">
<img src="{% static 'img/logo.svg' %}" alt="Логотип">
""",
                lang="html",
                title="Подключение в шаблоне",
            ),
            note(
                "`{% load static %}` нужен один раз в начале шаблона. В дочерних шаблонах он не наследуется — "
                "загружайте тег там, где используете.",
                tone="info",
            ),
            h("Медиафайлы"),
            p(
                "Для загрузок указывают папку и URL. В модели для картинки используют `ImageField`, который "
                "требует пакет Pillow."
            ),
            code(
                """
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
""",
                lang="python",
                title="settings.py",
            ),
            code(
                """
# mysite/urls.py — только для разработки
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # ...
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
""",
                lang="python",
                title="Раздача медиа в dev-режиме",
            ),
            h("Продакшен"),
            p(
                "На реальном сервере статику и медиа отдаёт nginx (или объектное хранилище), а не Django. "
                "Перед выкладкой запускают `python manage.py collectstatic`, чтобы собрать файлы в `STATIC_ROOT`."
            ),
            code("python manage.py collectstatic", lang="bash", title="Сбор статики"),
            note(
                "Никогда не запускайте `runserver` на продакшене. Это инструмент разработки: он медленный, "
                "небезопасный и не рассчитан на нагрузку.",
                tone="danger",
            ),
        ],
        tasks=[
            task(
                title="Загрузите тег",
                prompt="Напишите тег шаблона, который подключает библиотеку static.",
                solution="{% load static %}",
                checks=[
                    regex(r"\{%\s*load\s+static\s*%\}", fail="Нужен тег {% load static %}.")
                ],
                hint="Конструкция начинается с `{% load`.",
                difficulty=1,
            ),
            task(
                title="Картинка из static",
                prompt=(
                    "Вставьте `<img>` с `src`, указывающим на `img/logo.png` через тег static. "
                    "Атрибут `alt` можно не писать."
                ),
                solution='<img src="{% static \'img/logo.png\' %}">',
                checks=[
                    regex(
                        r"<img\s+[^>]*src\s*=\s*['\"]\{%\s*static\s+['\"]img/logo\.png['\"]\s*%\}['\"]",
                        fail="В src должен быть вызов {% static 'img/logo.png' %}.",
                    )
                ],
                hint="Тег static ставится вместо обычного пути внутри кавычек.",
                difficulty=2,
            ),
            task(
                title="Папка медиа",
                prompt="Задайте `MEDIA_ROOT` как папку `media` в корне проекта через `BASE_DIR`.",
                solution="MEDIA_ROOT = BASE_DIR / 'media'",
                checks=[
                    equals(
                        "MEDIA_ROOT = BASE_DIR / 'media'",
                        "MEDIA_ROOT = BASE_DIR / \"media\"",
                        "MEDIA_ROOT = os.path.join(BASE_DIR, 'media')",
                        fail="Используйте BASE_DIR и имя папки media.",
                    )
                ],
                hint="Современный путь: `BASE_DIR / 'media'`.",
                difficulty=2,
            ),
        ],
        quiz_list=[
            quiz(
                "Кто обычно отдаёт статику на продакшене?",
                ["Django runserver", "Nginx или CDN", "База данных"],
                1,
                "Django не предназначен для раздачи файлов под нагрузкой.",
            ),
            quiz(
                "Чем медиа отличается от статики?",
                [
                    "Медиа загружают пользователи, статику готовит разработчик",
                    "Медиа всегда больше по размеру",
                    "Статика хранится только в базе",
                ],
                0,
                "Отсюда разные настройки и стратегии хранения.",
            ),
        ],
    ),
]
