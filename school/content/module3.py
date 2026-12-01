"""Модуль 3. Данные: модели, ORM, связи, админка."""

from .helpers import code, contains, equals, h, lesson, note, ol, p, quiz, regex, table, task, ul

LEVEL = {
    "slug": "data",
    "title": "Данные",
    "subtitle": "Модели, миграции, ORM и админка",
    "description": "Учим Django хранить данные: проектируем таблицы, пишем запросы и получаем готовую админку.",
    "icon": "▤",
    "accent": "#f0a93b",
    "order": 3,
}

LESSONS = [
    lesson(
        slug="models-and-migrations",
        title="Модели и миграции",
        summary="Описание таблиц классом Model, поля, __str__ и две команды миграций.",
        minutes=14,
        theory=[
            h("Модель — это таблица, описанная классом"),
            p(
                "Каждый класс-наследник `models.Model` описывает таблицу. Атрибуты класса — колонки. "
                "Django сам создаст SQL и будет работать с разными базами данных через один интерфейс."
            ),
            code(
                """
# blog/models.py
from django.db import models

class Post(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    body = models.TextField()
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
""",
                lang="python",
                title="Первая модель",
            ),
            p(
                "`__str__` влияет на отображение объекта в админке, консоли и отладочных сообщениях. "
                "Без него вы увидите безликое `Post object (1)`. `Meta.ordering` задаёт сортировку по умолчанию."
            ),
            h("Поля, которые нужны чаще всего"),
            table(
                ["Поле", "Для чего", "Важные аргументы"],
                [
                    ["`CharField`", "Короткая строка", "`max_length` обязателен"],
                    ["`TextField`", "Длинный текст", "`blank=True` для необязательного"],
                    ["`SlugField`", "Часть URL", "`unique=True`"],
                    ["`IntegerField`", "Целое число", "`default`, `choices`"],
                    ["`BooleanField`", "Да/нет", "`default=False`"],
                    ["`DateTimeField`", "Дата и время", "`auto_now_add`, `auto_now`"],
                    ["`ImageField`", "Картинка", "`upload_to`, нужен Pillow"],
                    ["`ForeignKey`", "Связь многие-к-одному", "`on_delete`, `related_name`"],
                ],
                title="Шпаргалка по полям",
            ),
            h("null и blank — не одно и то же"),
            p(
                "`null=True` разрешает хранить `NULL` в базе. `blank=True` разрешает оставить поле пустым "
                "при валидации формы и админке. Для строк обычно используют `blank=True` и пустую строку, "
                "а не `null=True`."
            ),
            note(
                "Для `DateTimeField` c `auto_now_add=True` не нужно вручную передавать значение: Django "
                "проставит его при создании. `auto_now` обновляет дату при каждом сохранении.",
                tone="info",
            ),
            h("Миграции"),
            p(
                "Модель в Python — это ещё не таблица. Нужно создать миграцию (файл с изменениями схемы) "
                "и применить её к базе."
            ),
            code(
                """
python manage.py makemigrations
python manage.py migrate
""",
                lang="bash",
                title="Две команды",
            ),
            ol(
                "`makemigrations` сравнивает модели с историей миграций и создаёт новый файл в `migrations/`.",
                "`migrate` выполняет неприменённые миграции в базе и записывает результат в служебную таблицу.",
                "Файлы миграций хранят в репозитории: по ним разворачивают схему на других машинах.",
            ),
            p(
                "Посмотреть SQL, который будет выполнен, можно командой `python manage.py sqlmigrate blog 0001`. "
                "Прочитать все миграции без выполнения — `showmigrations`."
            ),
            h("SQL-вставки не нужны"),
            p(
                "После миграций работа с таблицей идёт через ORM: `Post.objects.create(...)`, `Post.objects.filter(...)`. "
                "Этому посвящён следующий урок."
            ),
        ],
        tasks=[
            task(
                title="Поле заголовка",
                prompt="Объявите в модели поле `title`: строка не длиннее 120 символов.",
                solution="title = models.CharField(max_length=120)",
                checks=[
                    regex(
                        r"title\s*=\s*models\.CharField\(\s*max_length\s*=\s*120\s*\)",
                        fail="Нужно CharField с max_length=120.",
                    )
                ],
                hint="Для строк используется `models.CharField` с обязательным `max_length`.",
                difficulty=1,
            ),
            task(
                title="Создание миграции",
                prompt="Какая команда создаёт файл миграции по изменениям моделей?",
                solution="python manage.py makemigrations",
                checks=[
                    equals(
                        "python manage.py makemigrations",
                        "py manage.py makemigrations",
                        "python3 manage.py makemigrations",
                        fail="Это команда makemigrations.",
                    )
                ],
                hint="Слово начинается с «migrat».",
                difficulty=1,
            ),
            task(
                title="Читаемое имя объекта",
                prompt=(
                    "Добавьте в модель метод `__str__`, который возвращает `self.title`. "
                    "Запишите определение метода."
                ),
                solution="""def __str__(self):
    return self.title""",
                checks=[
                    regex(
                        r"def\s+__str__\(\s*self\s*\)\s*:\s*return\s+self\.title",
                        fail="Нужен метод __str__ с self и return self.title.",
                    )
                ],
                hint="Не забудьте параметр `self`.",
                difficulty=2,
            ),
        ],
        quiz_list=[
            quiz(
                "Чем `null=True` отличается от `blank=True`?",
                [
                    "`null` — про базу, `blank` — про валидацию форм",
                    "Это синонимы",
                    "`blank` разрешает NULL в базе",
                ],
                0,
                "Эти аргументы решают разные задачи.",
            ),
            quiz(
                "Что делает `migrate`?",
                [
                    "Создаёт файл миграции",
                    "Применяет миграции к базе данных",
                    "Удаляет старые записи",
                ],
                1,
                "makemigrations готовит файл, migrate применяет его.",
            ),
        ],
    ),
    lesson(
        slug="orm",
        title="ORM и QuerySet",
        summary="objects, filter, get, create, lookups, сортировка и ленивые запросы.",
        minutes=15,
        theory=[
            h("Менеджер objects"),
            p(
                "У каждой модели есть менеджер `objects`. Через него строят запросы. Результат — `QuerySet`: "
                "коллекция объектов, которую можно фильтровать, сортировать и снова фильтровать."
            ),
            code(
                """
from blog.models import Post

Post.objects.all()                       # все записи
Post.objects.count()                     # количество
Post.objects.filter(published=True)      # только опубликованные
Post.objects.get(pk=1)                   # ровно одна запись
Post.objects.exclude(published=True)     # все, кроме опубликованных
""",
                lang="python",
                title="Базовые запросы",
            ),
            note(
                "`get()` требует ровно один результат. Если записей нет — `DoesNotExist`, если несколько — "
                "`MultipleObjectsReturned`. Для «может быть ноль или много» используйте `filter()`.",
                tone="warn",
            ),
            h("Условия и двойное подчёркивание"),
            p(
                "В ORM условия записывают через `поле__оператор`. Это работает и для связанных таблиц: "
                "`author__name` пройдёт по внешнему ключу."
            ),
            table(
                ["Запись", "Смысл"],
                [
                    ["`views__gt=100`", "больше 100"],
                    ["`views__gte=100`", "больше или равно"],
                    ["`title__icontains=\"django\"`", "содержит без учёта регистра"],
                    ["`created_at__year=2026`", "год равен 2026"],
                    ["`published_at__isnull=True`", "значение NULL"],
                    ["`pk__in=[1, 2, 3]`", "id из списка"],
                ],
                title="Частые lookups",
            ),
            code(
                """
Post.objects.filter(published=True, views__gt=100)
Post.objects.filter(title__icontains="django").order_by("-created_at")
Post.objects.filter(created_at__year=2026)[:5]
""",
                lang="python",
                title="Комбинирование",
            ),
            h("Создание, изменение, удаление"),
            code(
                """
post = Post.objects.create(title="Привет", slug="privet", body="Текст")

post.title = "Новый заголовок"
post.save()

post.delete()

Post.objects.filter(published=False).update(published=True)
""",
                lang="python",
                title="CRUD",
            ),
            p(
                "`update()` выполняет один SQL-запрос и не вызывает `save()` у каждого объекта. Это быстрее, "
                "но не сработают пользовательские переопределения `save` и сигналы."
            ),
            h("QuerySet ленивый"),
            p(
                "Построение QuerySet не обращается к базе. Запрос выполняется, когда вы начинаете перебирать "
                "результаты, приводите их к списку, считаете длину или выводите в шаблон."
            ),
            code(
                """
qs = Post.objects.filter(published=True)   # SQL пока не выполнен
qs = qs.order_by("-created_at")            # всё ещё не выполнен
posts = list(qs)                           # вот теперь запрос ушёл в базу
""",
                lang="python",
                title="Ленивость",
            ),
            p(
                "Полезные терминальные методы: `exists()` (есть ли хоть одна запись), `count()` (число), "
                "`first()` / `last()`, `values()` и `values_list()` для словарей и кортежей вместо моделей."
            ),
            h("Когда ORM не хватает"),
            p(
                "Сложную аналитику иногда проще выразить через `annotate`, `aggregate` и `F`-выражения. "
                "Сырой SQL остаётся запасным вариантом: `Post.objects.raw(\"SELECT ...\")`."
            ),
            code(
                """
from django.db.models import Count

authors = Author.objects.annotate(posts_count=Count("posts"))
for author in authors:
    print(author.name, author.posts_count)
""",
                lang="python",
                title="Аннотация",
            ),
        ],
        tasks=[
            task(
                title="Только опубликованные",
                prompt="Получите все записи модели `Post`, у которых `published=True`.",
                solution="Post.objects.filter(published=True)",
                checks=[
                    regex(
                        r"Post\.objects\.filter\(\s*published\s*=\s*True\s*\)",
                        fail="Используйте Post.objects.filter(published=True).",
                    )
                ],
                hint="Менеджер objects и метод filter.",
                difficulty=1,
            ),
            task(
                title="Создайте запись",
                prompt="Создайте запись `Post` с заголовком `Привет` через `objects.create`.",
                solution="Post.objects.create(title='Привет')",
                checks=[
                    regex(
                        r"Post\.objects\.create\(\s*title\s*=\s*['\"]Привет['\"]\s*\)",
                        fail="Вызовите Post.objects.create(title='Привет').",
                    )
                ],
                hint="create принимает поля как именованные аргументы.",
                difficulty=1,
            ),
            task(
                title="Популярные статьи",
                prompt="Отберите статьи, у которых поле `views` строго больше 100.",
                solution="Post.objects.filter(views__gt=100)",
                checks=[
                    regex(
                        r"Post\.objects\.filter\(\s*views__gt\s*=\s*100\s*\)",
                        fail="Для «больше» используется lookup views__gt.",
                    )
                ],
                hint="Двойное подчёркивание и сокращение gt.",
                difficulty=2,
            ),
        ],
        quiz_list=[
            quiz(
                "Чем `get()` отличается от `filter()`?",
                [
                    "get возвращает один объект или падает, filter — QuerySet",
                    "get работает только с id",
                    "filter нельзя сортировать",
                ],
                0,
                "get требует ровно одну запись.",
            ),
            quiz(
                "Когда QuerySet выполняет SQL-запрос?",
                [
                    "Сразу при вызове filter",
                    "При итерации, list, len или выводе в шаблон",
                    "Только после save",
                ],
                1,
                "QuerySet ленивый.",
            ),
            quiz(
                "Что означает `views__gte=100`?",
                ["views больше 100", "views больше или равно 100", "views не равно 100"],
                1,
                "gte — greater than or equal.",
            ),
        ],
    ),
    lesson(
        slug="relations",
        title="Связи между моделями",
        summary="ForeignKey, ManyToMany, related_name, on_delete и борьба с N+1.",
        minutes=15,
        theory=[
            h("Отношения — это тоже поля"),
            p(
                "В реляционной базе связь выражается внешним ключом. В Django для этого есть `ForeignKey` "
                "(многие-к-одному) и `ManyToManyField` (многие-ко-многим)."
            ),
            code(
                """
class Author(models.Model):
    name = models.CharField(max_length=100)

class Post(models.Model):
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="posts",
    )
    title = models.CharField(max_length=200)
    tags = models.ManyToManyField("Tag", blank=True)

class Tag(models.Model):
    name = models.CharField(max_length=50)
""",
                lang="python",
                title="Автор, статьи и теги",
            ),
            p(
                "У статьи один автор, у автора много статей. У статьи много тегов, у тега много статей — "
                "это и есть many-to-many."
            ),
            h("on_delete обязателен"),
            table(
                ["Значение", "Поведение при удалении автора"],
                [
                    ["`CASCADE`", "Удалить все его статьи"],
                    ["`PROTECT`", "Запретить удаление, пока есть статьи"],
                    ["`SET_NULL`", "Поставить NULL (нужен `null=True`)"],
                    ["`SET_DEFAULT`", "Подставить значение по умолчанию"],
                    ["`DO_NOTHING`", "Оставить как есть; почти всегда плохая идея"],
                ],
                title="Стратегии удаления",
            ),
            note(
                "`CASCADE` удобен, но опасен: одно удаление может унести тысячи записей. Для важных данных "
                "часто выбирают `PROTECT` и явное подтверждение.",
                tone="warn",
            ),
            h("related_name"),
            p(
                "Без `related_name` обратная связь называлась бы `post_set`. С именем `posts` код читается лучше "
                "и не конфликтует с другими связями."
            ),
            code(
                """
author = Author.objects.get(pk=1)
posts = author.posts.all()

post = Post.objects.get(pk=1)
print(post.author.name)
print(post.tags.all())
""",
                lang="python",
                title="Обращение по связи",
            ),
            h("N+1 запрос"),
            p(
                "Если вывести 50 статей и для каждой обратиться к `post.author.name`, Django сделает 51 запрос: "
                "один за статьями и по одному за автором. Это классическая проблема N+1."
            ),
            code(
                """
# 51 запрос
for post in Post.objects.all():
    print(post.author.name)

# 1 запрос
for post in Post.objects.select_related("author"):
    print(post.author.name)

# 2 запроса: статьи и теги
for post in Post.objects.prefetch_related("tags"):
    print(post.title, list(post.tags.all()))
""",
                lang="python",
                title="select_related и prefetch_related",
            ),
            p(
                "`select_related` делает JOIN и подходит для ForeignKey и OneToOne. `prefetch_related` выполняет "
                "отдельные запросы и склеивает результаты — его используют для ManyToMany и обратных связей."
            ),
            h("Своя таблица связи"),
            p(
                "Если у связи есть дополнительные поля (например, дата добавления тега), используют `through` "
                "и отдельную модель. Это даёт полный контроль над таблицей-связкой."
            ),
            code(
                """
class PostTag(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)
""",
                lang="python",
                title="through-модель",
            ),
        ],
        tasks=[
            task(
                title="Внешний ключ на автора",
                prompt=(
                    "Добавьте в `Post` поле `author`: внешний ключ на `Author`, `on_delete=models.CASCADE`, "
                    "`related_name='posts'`."
                ),
                solution="author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='posts')",
                checks=[
                    contains(
                        "author = models.ForeignKey(",
                        "Author",
                        "on_delete=models.CASCADE",
                        "related_name='posts'",
                        fail="Нужны Author, CASCADE и related_name='posts'.",
                    )
                ],
                hint="Порядок аргументов не важен, но все три обязательны.",
                difficulty=2,
            ),
            task(
                title="Статьи автора",
                prompt="Получите все статьи автора `author` через обратную связь `posts`.",
                solution="author.posts.all()",
                checks=[
                    regex(
                        r"author\.posts\.all\(\s*\)",
                        fail="Используйте related_name: author.posts.all().",
                    )
                ],
                hint="Обратная связь работает как менеджер.",
                difficulty=1,
            ),
            task(
                title="Многие-ко-многим",
                prompt="Добавьте в `Post` поле `tags`: связь многие-ко-многим с моделью `Tag`, необязательную.",
                solution="tags = models.ManyToManyField(Tag, blank=True)",
                checks=[
                    contains(
                        "tags = models.ManyToManyField(",
                        "Tag",
                        "blank=True",
                        fail="Нужен ManyToManyField на Tag с blank=True.",
                    )
                ],
                hint="Необязательность в формах — это `blank=True`.",
                difficulty=2,
            ),
        ],
        quiz_list=[
            quiz(
                "Какой метод решает проблему N+1 для ForeignKey?",
                ["`prefetch_related`", "`select_related`", "`values_list`"],
                1,
                "select_related делает JOIN для одиночных связей.",
            ),
            quiz(
                "Что делает on_delete=PROTECT?",
                [
                    "Запрещает удаление, пока есть связанные записи",
                    "Удаляет связанные записи",
                    "Обнуляет внешний ключ",
                ],
                0,
                "PROTECT защищает данные от каскадного удаления.",
            ),
            quiz(
                "Где хранится связь ManyToMany?",
                [
                    "В отдельной таблице-связке",
                    "В текстовом поле статьи",
                    "В cookie пользователя",
                ],
                0,
                "Django создаёт промежуточную таблицу автоматически.",
            ),
        ],
    ),
    lesson(
        slug="admin",
        title="Админка Django",
        summary="createsuperuser, регистрация моделей, list_display, поиск и фильтры.",
        minutes=10,
        theory=[
            h("Готовая панель управления"),
            p(
                "Админка уже подключена в `INSTALLED_APPS` и в корневом `urls.py` по адресу `/admin/`. "
                "Она позволяет управлять данными без написания собственных страниц."
            ),
            code(
                """
python manage.py createsuperuser
python manage.py runserver
""",
                lang="bash",
                title="Первый суперпользователь",
            ),
            p(
                "После входа админка покажет только группы и пользователей. Чтобы увидеть свои модели, "
                "их нужно зарегистрировать."
            ),
            h("Регистрация модели"),
            code(
                """
# blog/admin.py
from django.contrib import admin
from .models import Post

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "published", "created_at")
    list_filter = ("published", "created_at")
    search_fields = ("title", "body")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "created_at"
""",
                lang="python",
                title="Настройка списка",
            ),
            table(
                ["Параметр", "Что делает"],
                [
                    ["`list_display`", "Колонки в списке объектов"],
                    ["`list_filter`", "Фильтры справа"],
                    ["`search_fields`", "Поля для поиска"],
                    ["`list_editable`", "Редактирование прямо в списке"],
                    ["`readonly_fields`", "Поля только для чтения"],
                    ["`prepopulated_fields`", "Автозаполнение slug из заголовка"],
                    ["`date_hierarchy`", "Навигация по датам"],
                ],
                title="Частые настройки ModelAdmin",
            ),
            note(
                "`prepopulated_fields` работает только в админке. Если slug должен быть уникальным на уровне "
                "логики, добавьте проверку в модель или форму: два одинаковых заголовка дадут конфликт.",
                tone="warn",
            ),
            h("Связанные объекты"),
            p(
                "Комментарии к статье удобно редактировать прямо на странице статьи. Для этого используют "
                "inline-классы."
            ),
            code(
                """
class CommentInline(admin.TabularInline):
    model = Comment
    extra = 1

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    inlines = [CommentInline]
""",
                lang="python",
                title="Inline",
            ),
            h("Безопасность"),
            p(
                "Админка — это не просто «красивая таблица». Права суперпользователя дают полный доступ к данным, "
                "поэтому включайте двухфакторную защиту, не публикуйте `/admin/` без необходимости и не используйте "
                "пароль вроде `admin123`."
            ),
            note(
                "Для продакшена можно сменить адрес админки в `urls.py`, но это лишь слабая защита. "
                "Главное — сильные пароли и ограничение доступа.",
                tone="tip",
            ),
        ],
        tasks=[
            task(
                title="Суперпользователь",
                prompt="Создайте суперпользователя из командной строки.",
                solution="python manage.py createsuperuser",
                checks=[
                    equals(
                        "python manage.py createsuperuser",
                        "py manage.py createsuperuser",
                        "python3 manage.py createsuperuser",
                        fail="Команда называется createsuperuser.",
                    )
                ],
                hint="Она начинается с createsuper...",
                difficulty=1,
            ),
            task(
                title="Регистрация через декоратор",
                prompt=(
                    "Зарегистрируйте `Post` в админке через декоратор и класс `PostAdmin(admin.ModelAdmin)`."
                ),
                solution="""@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    pass""",
                checks=[
                    contains(
                        "@admin.register(Post)",
                        "class PostAdmin(admin.ModelAdmin)",
                        fail="Нужен декоратор @admin.register(Post) и класс PostAdmin.",
                    )
                ],
                hint="Декоратор ставится над классом.",
                difficulty=2,
            ),
            task(
                title="Колонки списка",
                prompt="Для `PostAdmin` задайте `list_display` с полями `title` и `published` (кортеж).",
                solution="list_display = ('title', 'published')",
                checks=[
                    regex(
                        r"list_display\s*=\s*\(\s*['\"]title['\"]\s*,\s*['\"]published['\"]\s*,?\s*\)",
                        fail="Нужен кортеж ('title', 'published').",
                    )
                ],
                hint="Это атрибут класса ModelAdmin.",
                difficulty=1,
            ),
        ],
        quiz_list=[
            quiz(
                "Где настраивается внешний вид списка объектов в админке?",
                ["В классе ModelAdmin", "В settings.py", "В models.py обязательно"],
                0,
                "ModelAdmin описывает поведение модели в админке.",
            ),
            quiz(
                "Что делает list_filter?",
                ["Добавляет фильтры в правую панель", "Сортирует записи", "Скрывает поля"],
                0,
                "Фильтры строятся по указанным полям.",
            ),
        ],
    ),
]
