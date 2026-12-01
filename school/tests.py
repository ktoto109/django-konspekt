import io
import json

from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse

from .checks import evaluate
from .models import Lesson, LessonProgress, Level, Task, TaskProgress


class SeededTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=io.StringIO())


class ContentTests(SeededTestCase):
    def test_content_loaded(self):
        self.assertEqual(Level.objects.count(), 4)
        self.assertEqual(Lesson.objects.count(), 15)
        self.assertEqual(Task.objects.count(), 45)
        for lesson in Lesson.objects.all():
            self.assertTrue(lesson.theory, lesson.slug)
            self.assertTrue(lesson.quiz, lesson.slug)
            self.assertGreaterEqual(lesson.tasks.count(), 1, lesson.slug)

    def test_every_solution_passes_its_checks(self):
        for task in Task.objects.all():
            ok, message = evaluate(task, task.solution)
            self.assertTrue(ok, f"{task.slug}: {message}")

    def test_empty_answer_is_rejected(self):
        task = Task.objects.first()
        ok, _ = evaluate(task, "   ")
        self.assertFalse(ok)

    def test_wrong_answer_is_rejected(self):
        task = Task.objects.get(slug="how-django-works-1")
        ok, _ = evaluate(task, "model view")
        self.assertFalse(ok)


class PageTests(SeededTestCase):
    def test_home(self):
        response = self.client.get(reverse("school:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django с нуля")
        self.assertContains(response, Level.objects.first().title)

    def test_level_page(self):
        level = Level.objects.first()
        response = self.client.get(level.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, level.lessons.first().title)

    def test_lesson_page(self):
        lesson = Lesson.objects.first()
        response = self.client.get(lesson.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, lesson.title)
        self.assertContains(response, "Ваш ответ")

    def test_quiz_page(self):
        lesson = Lesson.objects.first()
        response = self.client.get(reverse("school:quiz", args=[lesson.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Проверить ответы")

    def test_practice_page_and_filters(self):
        response = self.client.get(reverse("school:practice"))
        self.assertEqual(response.status_code, 200)
        response = self.client.get(reverse("school:practice"), {"status": "todo", "level": "start"})
        self.assertEqual(response.status_code, 200)

    def test_task_page(self):
        task = Task.objects.first()
        response = self.client.get(task.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, task.title)
        self.assertContains(response, "Проверить ответ")

    def test_dashboard(self):
        response = self.client.get(reverse("school:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Мой прогресс")

    def test_unknown_lesson_returns_404(self):
        response = self.client.get(reverse("school:lesson", args=["no-such-lesson"]))
        self.assertEqual(response.status_code, 404)

    def test_all_content_pages_open(self):
        for level in Level.objects.all():
            self.assertEqual(self.client.get(level.get_absolute_url()).status_code, 200, level.slug)
        for lesson in Lesson.objects.all():
            self.assertEqual(self.client.get(lesson.get_absolute_url()).status_code, 200, lesson.slug)
            self.assertEqual(self.client.get(reverse("school:quiz", args=[lesson.slug])).status_code, 200)
        for task in Task.objects.all():
            self.assertEqual(self.client.get(task.get_absolute_url()).status_code, 200, task.slug)

    def test_robots_txt(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Disallow: /admin/", response.content.decode())


class SecurityTests(SeededTestCase):
    def test_check_api_requires_csrf(self):
        task = Task.objects.first()
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            reverse("school:api_task_check", args=[task.id]),
            data=json.dumps({"answer": task.solution}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(TaskProgress.objects.filter(task=task).exists())


class ProgressTests(SeededTestCase):
    def test_task_check_wrong_then_right(self):
        task = Task.objects.first()
        url = reverse("school:api_task_check", args=[task.id])

        response = self.client.post(
            url, data=json.dumps({"answer": "чепуха"}), content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["ok"])
        self.assertFalse(TaskProgress.objects.get(task=task).solved)

        response = self.client.post(
            url, data=json.dumps({"answer": task.solution}), content_type="application/json"
        )
        payload = response.json()
        self.assertTrue(payload["ok"])
        self.assertTrue(payload["solved"])
        progress = TaskProgress.objects.get(task=task)
        self.assertTrue(progress.solved)
        self.assertEqual(progress.attempts, 2)

    def test_lesson_completion_toggles(self):
        lesson = Lesson.objects.first()
        url = reverse("school:api_lesson_complete", args=[lesson.id])

        first = self.client.post(url).json()
        self.assertTrue(first["done"])
        self.assertEqual(first["done_lessons"], 1)

        second = self.client.post(url).json()
        self.assertFalse(second["done"])
        self.assertEqual(second["done_lessons"], 0)

    def test_quiz_all_correct(self):
        lesson = Lesson.objects.first()
        data = {f"q{index}": str(item["answer"]) for index, item in enumerate(lesson.quiz)}
        response = self.client.post(reverse("school:quiz", args=[lesson.slug]), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Отличная работа")
        progress = LessonProgress.objects.get(lesson=lesson)
        self.assertEqual(progress.quiz_correct, len(lesson.quiz))
        self.assertEqual(progress.quiz_total, len(lesson.quiz))

    def test_quiz_partial_score(self):
        lesson = Lesson.objects.first()
        data = {}
        for index, item in enumerate(lesson.quiz):
            data[f"q{index}"] = str((item["answer"] + 1) % len(item["options"]))
        self.client.post(reverse("school:quiz", args=[lesson.slug]), data)
        progress = LessonProgress.objects.get(lesson=lesson)
        self.assertEqual(progress.quiz_correct, 0)

    def test_reset_progress(self):
        task = Task.objects.first()
        self.client.post(
            reverse("school:api_task_check", args=[task.id]),
            data=json.dumps({"answer": task.solution}),
            content_type="application/json",
        )
        self.assertEqual(TaskProgress.objects.count(), 1)
        response = self.client.post(reverse("school:reset_progress"))
        self.assertRedirects(response, reverse("school:dashboard"))
        self.assertEqual(TaskProgress.objects.count(), 0)
        self.assertEqual(LessonProgress.objects.count(), 0)
