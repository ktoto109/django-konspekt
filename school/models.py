from django.db import models
from django.urls import reverse


class Level(models.Model):
    """Модуль курса: группа уроков с общей темой."""

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=80)
    subtitle = models.CharField(max_length=160, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=8, default="◆")
    accent = models.CharField(max_length=20, default="#44b78b")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "Модуль"
        verbose_name_plural = "Модули"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("school:level", args=[self.slug])


class Lesson(models.Model):
    level = models.ForeignKey(Level, related_name="lessons", on_delete=models.CASCADE)
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=140)
    summary = models.CharField(max_length=240, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    minutes = models.PositiveSmallIntegerField(default=10)
    theory = models.JSONField(default=list)
    quiz = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["level__order", "order"]
        verbose_name = "Урок"
        verbose_name_plural = "Уроки"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("school:lesson", args=[self.slug])

    @property
    def number_in_level(self):
        return self.order

    @property
    def task_count(self):
        return self.tasks.count()


class Task(models.Model):
    """Практическая задача в стиле code.mu: условие, поле ответа, эталон."""

    lesson = models.ForeignKey(Lesson, related_name="tasks", on_delete=models.CASCADE)
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=140)
    prompt = models.TextField()
    starter = models.TextField(blank=True)
    solution = models.TextField()
    checks = models.JSONField(default=list)
    hint = models.CharField(max_length=300, blank=True)
    difficulty = models.PositiveSmallIntegerField(default=1)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["lesson__order", "order"]
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"

    def __str__(self):
        return f"{self.lesson.title}: {self.title}"

    def get_absolute_url(self):
        return reverse("school:task", args=[self.slug])


class Learner(models.Model):
    """Гость без регистрации: прогресс привязан к ключу сессии."""

    key = models.CharField(max_length=64, unique=True)
    created = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Гость {self.key[:10]}…"


class LessonProgress(models.Model):
    learner = models.ForeignKey(Learner, related_name="lessons", on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, related_name="progress", on_delete=models.CASCADE)
    theory_done = models.BooleanField(default=False)
    quiz_correct = models.PositiveSmallIntegerField(default=0)
    quiz_total = models.PositiveSmallIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("learner", "lesson")]
        verbose_name = "Прогресс по уроку"
        verbose_name_plural = "Прогресс по урокам"


class TaskProgress(models.Model):
    learner = models.ForeignKey(Learner, related_name="tasks", on_delete=models.CASCADE)
    task = models.ForeignKey(Task, related_name="progress", on_delete=models.CASCADE)
    solved = models.BooleanField(default=False)
    attempts = models.PositiveSmallIntegerField(default=0)
    last_code = models.TextField(blank=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("learner", "task")]
        verbose_name = "Прогресс по задаче"
        verbose_name_plural = "Прогресс по задачам"
