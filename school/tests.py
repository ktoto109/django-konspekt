import json

from django.test import Client, TestCase
from django.urls import reverse

from .checks import evaluate
from .content import get_task, LESSONS, TASKS


class ContentTests(TestCase):
    def test_counts(self):
        self.assertEqual(len(LESSONS), 15)
        self.assertEqual(len(TASKS), 45)

    def test_every_solution_passes(self):
        for item in TASKS:
            task = item["task"]
            ok, message = evaluate(task, task["solution"])
            self.assertTrue(ok, f"{task['slug']}: {message}")

    def test_empty_and_wrong_answers_rejected(self):
        task = get_task("how-django-works-1")["task"]
        self.assertFalse(evaluate(task, "   ")[0])
        self.assertFalse(evaluate(task, "model view")[0])


class PageTests(TestCase):
    def test_home(self):
        response = self.client.get(reverse("school:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django: коротко и по делу")

    def test_all_lessons_open(self):
        for item in LESSONS:
            lesson = item["lesson"]
            response = self.client.get(reverse("school:lesson", args=[lesson["slug"]]))
            self.assertEqual(response.status_code, 200, lesson["slug"])
            self.assertContains(response, lesson["title"])

    def test_practice(self):
        response = self.client.get(reverse("school:practice"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Все задачи")

    def test_unknown_lesson(self):
        response = self.client.get(reverse("school:lesson", args=["no-such-lesson"]))
        self.assertEqual(response.status_code, 404)

    def test_robots(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Disallow: /admin/", response.content.decode())


class CheckApiTests(TestCase):
    def test_wrong_answer(self):
        task = get_task("how-django-works-1")["task"]
        response = self.client.post(
            reverse("school:check_task", args=[task["slug"]]),
            data=json.dumps({"answer": "неправильно"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["ok"])

    def test_right_answer(self):
        task = get_task("how-django-works-1")["task"]
        response = self.client.post(
            reverse("school:check_task", args=[task["slug"]]),
            data=json.dumps({"answer": task["solution"]}),
            content_type="application/json",
        )
        self.assertTrue(response.json()["ok"])

    def test_csrf_required(self):
        task = get_task("how-django-works-1")["task"]
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            reverse("school:check_task", args=[task["slug"]]),
            data=json.dumps({"answer": task["solution"]}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)
