"""Модуль 4. Формы, доступ, классовые представления и запуск в продакшен."""

from .helpers import code, contains, equals, h, lesson, note, ol, p, quiz, regex, table, task, ul

LEVEL = {
    "slug": "mastery",
    "title": "Мастерство",
    "subtitle": "Формы, авторизация, CBV, тесты и деплой",
    "description": "Доводим проект до вида, который не стыдно показать: безопасные формы, доступы и проверки.",
    "icon": "✦",
    "accent": "#b47cff",
    "order": 4,
}

LESSONS = [
    lesson(
        slug="forms",
        title="Формы и валидация",
        summary="forms.Form, ModelForm, cleaned_data, ошибки и CSRF-токен.",
        minutes=14,
        theory=[
            h("Форма — это не только HTML"),
            p(
                "Форма в Django умеет три вещи: отрисовать поля, принять данные и проверить их. "
                "Валидация на сервере обязательна, даже если она уже есть в JavaScript."
            ),
            code(
                """
# blog/forms.py
from django import forms

class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, label="Имя")
    email = forms.EmailField(label="E-mail")
    message = forms.CharField(widget=forms.Textarea, label="Сообщение")
    agree = forms.BooleanField(label="Согласен с правилами")
""",
                lang="python",
                title="Обычная форма",
            ),
            h("Представление с формой"),
            p(
                "На GET показываем пустую форму. На POST передаём данные в форму и проверяем `is_valid()`. "
                "Если данные корректны, работаем с `cleaned_data` — уже приведёнными и проверенными значениями."
            ),
            code(
                """
from django.shortcuts import render, redirect
from .forms import ContactForm

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"]
            send_message(name, form.cleaned_data["message"])
            return redirect("blog:thanks")
    else:
        form = ContactForm()
    return render(request, "blog/contact.html", {"form": form})
""",
                lang="python",
                title="Обработка",
            ),
            code(
                """
<form method="post" novalidate>
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">Отправить</button>
</form>
""",
                lang="html",
                title="Шаблон",
            ),
            note(
                "`{% csrf_token %}` обязателен в каждой POST-форме. Без него Django вернёт 403. "
                "Токен защищает от подделки запросов с чужих сайтов.",
                tone="danger",
            ),
            h("Своя проверка"),
            p(
                "Метод `clean_<поле>` проверяет одно поле. `clean()` — всю форму целиком. "
                "Ошибку добавляют через `self.add_error()` или выбрасывая `ValidationError`."
            ),
            code(
                """
class ContactForm(forms.Form):
    # ...
    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Имя слишком короткое")
        return name

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("agree") is False:
            self.add_error("agree", "Без согласия отправить нельзя")
        return cleaned
""",
                lang="python",
                title="Кастомная валидация",
            ),
            h("ModelForm"),
            p(
                "`ModelForm` строит поля по модели и умеет сохранять объект. Это самый частый вариант формы "
                "для CRUD-страниц."
            ),
            code(
                """
from django import forms
from .models import Post

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "slug", "body", "published"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 8, "class": "editor"}),
        }
""",
                lang="python",
                title="ModelForm",
            ),
            code(
                """
form = PostForm(request.POST)
if form.is_valid():
    post = form.save()
    return redirect(post.get_absolute_url())
""",
                lang="python",
                title="Сохранение",
            ),
            h("Ошибки в шаблоне"),
            p(
                "`{{ form.as_p }}` рисует поля и ошибки автоматически. Для полного контроля перебирают поля "
                "вручную: `{{ field.label_tag }}`, `{{ field }}`, `{{ field.errors }}`. Не забывайте про "
                "`{{ form.non_field_errors }}`."
            ),
            note(
                "Никогда не доверяйте данным из формы до `is_valid()`. И не выводите `cleaned_data` как HTML "
                "без экранирования: это пользовательский ввод.",
                tone="warn",
            ),
        ],
        tasks=[
            task(
                title="Поле имени",
                prompt="Объявите в форме поле `name` — строка не длиннее 100 символов.",
                solution="name = forms.CharField(max_length=100)",
                checks=[
                    regex(
                        r"name\s*=\s*forms\.CharField\(\s*max_length\s*=\s*100\s*\)",
                        fail="Нужно forms.CharField с max_length=100.",
                    )
                ],
                hint="Это поле формы, а не модели: `forms.CharField`.",
                difficulty=1,
            ),
            task(
                title="Защита формы",
                prompt="Добавьте в HTML-форму тег CSRF-токена.",
                solution="{% csrf_token %}",
                checks=[
                    regex(r"\{%\s*csrf_token\s*%\}", fail="Нужен тег {% csrf_token %}.")
                ],
                hint="Он ставится сразу после открывающего `<form method=\"post\">`.",
                difficulty=1,
            ),
            task(
                title="ModelForm для статьи",
                prompt=(
                    "Опишите `PostForm(forms.ModelForm)` с моделью `Post` и полями `title`, `body`."
                ),
                solution="""class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'body']""",
                checks=[
                    contains(
                        "class PostForm(forms.ModelForm)",
                        "class Meta",
                        "model = Post",
                        "fields",
                        fail="Нужны ModelForm, Meta с model=Post и fields.",
                    ),
                    regex(
                        r"fields\s*=\s*[\(\[]\s*['\"]title['\"]\s*,\s*['\"]body['\"]",
                        fail="В fields должны быть title и body.",
                    ),
                ],
                hint="Поля перечисляются внутри `class Meta`.",
                difficulty=2,
            ),
        ],
        quiz_list=[
            quiz(
                "Где лежат проверенные данные после `form.is_valid()`?",
                ["В `form.data`", "В `form.cleaned_data`", "В `request.POST`"],
                1,
                "cleaned_data содержит приведённые значения.",
            ),
            quiz(
                "Что будет, если забыть `{% csrf_token %}`?",
                ["Форма отправится, но данные потеряются", "Django вернёт 403", "Форма станет невалидной"],
                1,
                "CSRF-защита отклонит POST.",
            ),
        ],
    ),
    lesson(
        slug="auth",
        title="Аутентификация",
        summary="User, authenticate, login, logout, login_required и LoginRequiredMixin.",
        minutes=13,
        theory=[
            h("Пользователи уже есть"),
            p(
                "Приложение `django.contrib.auth` создаёт модель `User` и таблицы прав. Пользователя можно "
                "создать в админке или командой `createsuperuser`. Пароль хранится не в открытом виде, "
                "а в виде хеша."
            ),
            h("Вход"),
            p(
                "Сначала `authenticate` проверяет пару логин/пароль и возвращает пользователя или `None`. "
                "Затем `login` записывает идентификатор в сессию."
            ),
            code(
                """
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect

def login_view(request):
    error = None
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("blog:index")
        error = "Неверный логин или пароль"
    return render(request, "auth/login.html", {"error": error})
""",
                lang="python",
                title="Ручной вход",
            ),
            note(
                "Встроенные `LoginView` и `LogoutView` из `django.contrib.auth.views` уже умеют это и работают "
                "с шаблоном по умолчанию `registration/login.html`. Для учебного проекта удобнее начать с них, "
                "а ручной код писать, когда нужна нестандартная логика.",
                tone="tip",
            ),
            h("Выход"),
            p(
                "`logout(request)` очищает сессию. В современных версиях Django встроенное представление выхода "
                "принимает только POST — это защита от выхода по ссылке, которую может подсунуть чужой сайт."
            ),
            code(
                """
<form method="post" action="{% url 'logout' %}">
  {% csrf_token %}
  <button type="submit">Выйти</button>
</form>
""",
                lang="html",
                title="Кнопка выхода",
            ),
            h("Закрываем страницы"),
            p(
                "Для функций используют декоратор `login_required`, для классов — миксин `LoginRequiredMixin`. "
                "Неавторизованного гостя перенаправят на страницу входа и вернут обратно после успешного входа."
            ),
            code(
                """
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    return render(request, "dashboard.html")
""",
                lang="python",
                title="Декоратор",
            ),
            code(
                """
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard.html"
    login_url = "/login/"
""",
                lang="python",
                title="Миксин",
            ),
            p(
                "Миксин должен стоять **первым** в списке базовых классов, иначе его метод не попадёт в цепочку "
                "наследования раньше, чем метод представления."
            ),
            h("Права и группы"),
            p(
                "У пользователя есть `is_staff` (доступ в админку) и `is_superuser` (все права). Более тонкая "
                "настройка — группы и `Permission`. В шаблоне удобно проверять `{% if perms.blog.change_post %}`."
            ),
            note(
                "Не показывайте ссылку на удаление только тем, кому нельзя: скрытая кнопка не защищает. "
                "Проверка прав должна быть и на сервере.",
                tone="danger",
            ),
        ],
        tasks=[
            task(
                title="Запишите вход",
                prompt="Вызовите функцию входа, передав `request` и найденного `user`.",
                solution="login(request, user)",
                checks=[
                    regex(r"login\(\s*request\s*,\s*user\s*\)", fail="Нужен вызов login(request, user).")
                ],
                hint="Функция называется так же, как и действие.",
                difficulty=1,
            ),
            task(
                title="Закройте представление",
                prompt="Добавьте к функции `dashboard` декоратор, требующий авторизации.",
                solution="@login_required",
                checks=[
                    equals("@login_required", fail="Декоратор — @login_required.")
                ],
                hint="Начинается с собаки.",
                difficulty=1,
            ),
            task(
                title="Защита класса",
                prompt="Сделайте так, чтобы `DashboardView` требовал входа: добавьте подходящий миксин в базовые классы.",
                solution="class DashboardView(LoginRequiredMixin, TemplateView):",
                checks=[
                    regex(
                        r"class\s+DashboardView\(\s*LoginRequiredMixin\s*,\s*TemplateView\s*\)",
                        fail="LoginRequiredMixin должен идти первым перед TemplateView.",
                    )
                ],
                hint="Миксин ставится первым в списке наследования.",
                difficulty=2,
            ),
        ],
        quiz_list=[
            quiz(
                "Что возвращает `authenticate`, если пароль неверный?",
                ["`None`", "Исключение", "Анонимного пользователя"],
                0,
                "Поэтому проверяют `if user is not None`.",
            ),
            quiz(
                "Зачем `LoginRequiredMixin` ставить первым?",
                [
                    "Чтобы его dispatch сработал раньше dispatch представления",
                    "Чтобы ускорить страницу",
                    "Это не имеет значения",
                ],
                0,
                "MRO обрабатывает миксин до базового представления.",
            ),
            quiz(
                "Почему встроенный выход теперь требует POST?",
                [
                    "Чтобы чужой сайт не мог разлогинить пользователя",
                    "Чтобы работали cookie",
                    "Из-за ограничений SQLite",
                ],
                0,
                "Это защита от CSRF и навязчивых ссылок.",
            ),
        ],
    ),
    lesson(
        slug="cbv",
        title="Классовые представления",
        summary="View, TemplateView, ListView, DetailView, get_context_data и as_view.",
        minutes=13,
        theory=[
            h("Когда функция разрастается"),
            p(
                "Функция удобна для простого сценария. Но у списка, карточки и формы много общего: получить "
                "объект, проверить доступ, собрать контекст, выбрать шаблон. Классовые представления (CBV) "
                "выносят это в переиспользуемые методы."
            ),
            code(
                """
from django.views.generic import ListView
from .models import Post

class PostListView(ListView):
    model = Post
    template_name = "blog/post_list.html"
    context_object_name = "posts"
    paginate_by = 10

    def get_queryset(self):
        return super().get_queryset().filter(published=True)
""",
                lang="python",
                title="ListView",
            ),
            p(
                "`ListView` сам получит QuerySet, назовёт его `post_list` (или `posts` из `context_object_name`), "
                "добавит пагинацию и отрисует шаблон. Вам остаётся переопределить то, что действительно отличается."
            ),
            h("Карточка объекта"),
            code(
                """
from django.views.generic import DetailView

class PostDetailView(DetailView):
    model = Post
    template_name = "blog/post_detail.html"
    context_object_name = "post"
""",
                lang="python",
                title="DetailView",
            ),
            p(
                "`DetailView` ищет объект по `pk` или `slug` из URL. Если объекта нет — вернёт 404. "
                "Шаблон по умолчанию строится по имени модели, но лучше задавать `template_name` явно."
            ),
            h("Маршруты"),
            code(
                """
from django.urls import path
from .views import PostListView, PostDetailView

urlpatterns = [
    path("", PostListView.as_view(), name="post_list"),
    path("<int:pk>/", PostDetailView.as_view(), name="post_detail"),
]
""",
                lang="python",
                title="as_view",
            ),
            note(
                "`as_view()` превращает класс в функцию, которую ждёт `path`. Без вызова метода маршрут получит "
                "класс и упадёт с ошибкой.",
                tone="warn",
            ),
            h("Свой контекст"),
            p(
                "Метод `get_context_data` добавляет данные в шаблон. Обязательно вызывайте `super()` и "
                "дописывайте в полученный словарь."
            ),
            code(
                """
class PostDetailView(DetailView):
    model = Post

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["related"] = Post.objects.filter(published=True)[:3]
        return context
""",
                lang="python",
                title="Дополнительный контекст",
            ),
            h("Другие полезные классы"),
            table(
                ["Класс", "Задача"],
                [
                    ["`TemplateView`", "Просто отрисовать шаблон"],
                    ["`ListView`", "Список объектов"],
                    ["`DetailView`", "Один объект"],
                    ["`CreateView`", "Форма создания"],
                    ["`UpdateView`", "Форма редактирования"],
                    ["`DeleteView`", "Подтверждение удаления"],
                    ["`FormView`", "Обычная форма без модели"],
                ],
                title="Семейство generic views",
            ),
            p(
                "Не нужно переписывать всё на классы. Смешивайте подходы: простые страницы функциями, "
                "CRUD — generic views. Главное, чтобы код оставался понятным."
            ),
        ],
        tasks=[
            task(
                title="Маршрут на класс",
                prompt=(
                    "Подключите `PostListView` по адресу `posts/` с именем `post_list`. "
                    "Не забудьте превратить класс в представление."
                ),
                solution='path("posts/", PostListView.as_view(), name="post_list")',
                checks=[
                    regex(
                        r"path\(\s*['\"]posts/['\"]\s*,\s*PostListView\.as_view\(\s*\)\s*,\s*name\s*=\s*['\"]post_list['\"]\s*\)",
                        fail="Нужен path('posts/', PostListView.as_view(), name='post_list').",
                    )
                ],
                hint="У класса вызывают `as_view()`.",
                difficulty=2,
            ),
            task(
                title="Список статей",
                prompt="Опишите `PostListView(ListView)` с моделью `Post` и шаблоном `blog/list.html`.",
                solution="""class PostListView(ListView):
    model = Post
    template_name = 'blog/list.html'""",
                checks=[
                    contains(
                        "class PostListView(ListView)",
                        "model = Post",
                        "template_name = 'blog/list.html'",
                        fail="Нужны ListView, model=Post и template_name.",
                    )
                ],
                hint="Два атрибута класса.",
                difficulty=2,
            ),
            task(
                title="Имя в контексте",
                prompt=(
                    "В `PostListView` задайте имя `posts` для списка объектов в шаблоне."
                ),
                solution="context_object_name = 'posts'",
                checks=[
                    equals(
                        "context_object_name = 'posts'",
                        fail="Атрибут называется context_object_name.",
                    )
                ],
                hint="`context_object_name`.",
                difficulty=1,
            ),
        ],
        quiz_list=[
            quiz(
                "Зачем нужен `as_view()`?",
                [
                    "Он превращает класс в функцию-представление",
                    "Он создаёт экземпляр модели",
                    "Он включает кэширование",
                ],
                0,
                "path ожидает вызываемый объект.",
            ),
            quiz(
                "Какой класс покажет один объект по pk?",
                ["`ListView`", "`DetailView`", "`TemplateView`"],
                1,
                "DetailView работает с одним объектом.",
            ),
        ],
    ),
    lesson(
        slug="tests-and-deploy",
        title="Тесты и деплой",
        summary="TestCase, Client, assertContains, check --deploy и чек-лист выкладки.",
        minutes=15,
        theory=[
            h("Зачем писать тесты"),
            p(
                "Тест фиксирует поведение: если завтра кто-то сломает маршрут или шаблон, вы узнаете об этом "
                "до пользователей. Начинать достаточно с нескольких проверок ключевых страниц."
            ),
            code(
                """
# blog/tests.py
from django.test import TestCase
from django.urls import reverse

class PostTests(TestCase):
    def test_list_page_opens(self):
        response = self.client.get(reverse("blog:post_list"))
        self.assertEqual(response.status_code, 200)

    def test_title_on_page(self):
        response = self.client.get(reverse("blog:post_list"))
        self.assertContains(response, "Блог")
""",
                lang="python",
                title="Первый тест",
            ),
            p(
                "`TestCase` создаёт временную базу и откатывает изменения после каждого теста. "
                "Тестовый клиент `self.client` умеет делать GET и POST, хранить сессию и проверять редиректы."
            ),
            table(
                ["Проверка", "Смысл"],
                [
                    ["`assertEqual(a, b)`", "Значения равны"],
                    ["`assertTrue(x)`", "Условие истинно"],
                    ["`assertContains(response, text)`", "Текст есть в ответе"],
                    ["`assertRedirects(response, url)`", "Был редирект на url"],
                    ["`assertTemplateUsed(response, name)`", "Использован шаблон"],
                ],
                title="Методы assert",
            ),
            code(
                """
python manage.py test
python manage.py test blog
""",
                lang="bash",
                title="Запуск тестов",
            ),
            h("Перед выкладкой"),
            p(
                "Django умеет проверять настройки на типичные ошибки продакшена командой `check --deploy`. "
                "Она не заменяет здравый смысл, но ловит забытый `DEBUG` и слабые cookie."
            ),
            code(
                """
python manage.py check --deploy
python manage.py collectstatic
""",
                lang="bash",
                title="Проверки",
            ),
            ol(
                "`DEBUG = False` и `ALLOWED_HOSTS` с реальным доменом.",
                "`SECRET_KEY` из переменной окружения, а не из репозитория.",
                "`collectstatic` выполнен, статику отдаёт nginx или CDN.",
                "База данных — PostgreSQL или другая СУБД, а не учебный SQLite.",
                "Настроены резервные копии и логирование.",
                "Запуск через gunicorn/uvicorn + reverse proxy, а не `runserver`.",
                "HTTPS, `SECURE_SSL_REDIRECT`, безопасные cookie.",
            ),
            note(
                "Не выкладывайте `.env`, `db.sqlite3` и папку `venv` в публичный репозиторий. "
                "Секреты — только через переменные окружения.",
                tone="danger",
            ),
            h("Минимальный запуск"),
            code(
                """
pip install gunicorn
gunicorn mysite.wsgi:application --bind 0.0.0.0:8000
""",
                lang="bash",
                title="Linux / сервер",
            ),
            p(
                "На Windows gunicorn не работает. Для локального «почти продакшена» используют `waitress` "
                "или запускают проект в Docker/WSL. Для учебного проекта достаточно понять принцип: "
                "WSGI-сервер принимает запросы, Django обрабатывает."
            ),
        ],
        tasks=[
            task(
                title="Метод теста",
                prompt=(
                    "Добавьте в `PostTests` метод, который проверяет, что страница списка отдаёт код 200. "
                    "Используйте `self.client.get` и `self.assertEqual`."
                ),
                solution="""def test_list_page_opens(self):
    response = self.client.get('/posts/')
    self.assertEqual(response.status_code, 200)""",
                checks=[
                    contains(
                        "def test_",
                        "self.client.get(",
                        "self.assertEqual(",
                        "status_code",
                        "200",
                        fail="Нужен метод test_, GET через client и проверка status_code == 200.",
                    )
                ],
                hint="Метод теста обязательно начинается с `test_`.",
                difficulty=2,
            ),
            task(
                title="Запуск тестов",
                prompt="Какой командой запустить все тесты проекта?",
                solution="python manage.py test",
                checks=[
                    equals(
                        "python manage.py test",
                        "py manage.py test",
                        "python3 manage.py test",
                        fail="Команда — manage.py test.",
                    )
                ],
                hint="Последнее слово — test.",
                difficulty=1,
            ),
            task(
                title="Проверка продакшена",
                prompt="Запустите проверку настроек с флагом deploy.",
                solution="python manage.py check --deploy",
                checks=[
                    regex(
                        r"manage\.py\s+check\s+--deploy",
                        fail="Нужно manage.py check --deploy.",
                    )
                ],
                hint="Флаг пишется через два дефиса.",
                difficulty=1,
            ),
        ],
        quiz_list=[
            quiz(
                "Что обязательно поменять перед публикацией сайта?",
                ["`DEBUG` на False", "Название проекта", "Цвет админки"],
                0,
                "С включённым DEBUG нельзя показывать проект пользователям.",
            ),
            quiz(
                "Какой командой собрать статику в STATIC_ROOT?",
                ["`collectstatic`", "`makemigrations`", "`runserver`"],
                0,
                "collectstatic собирает файлы из приложений и общих папок.",
            ),
            quiz(
                "Почему runserver не подходит для продакшена?",
                [
                    "Он не рассчитан на нагрузку и небезопасен",
                    "Он не умеет отдавать HTML",
                    "Он работает только с PostgreSQL",
                ],
                0,
                "Для сервера нужен WSGI/ASGI-сервер и прокси.",
            ),
        ],
    ),
]
