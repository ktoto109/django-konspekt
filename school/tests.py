from django.test import TestCase
from django.urls import reverse

from .content import LESSONS, TASKS


class ContentTests(TestCase):
    def test_counts(self):
        self.assertEqual(len(LESSONS), 15)
        self.assertEqual(len(TASKS), 45)

    def test_content_is_filled(self):
        for item in LESSONS:
            lesson = item["lesson"]
            self.assertTrue(lesson["theory"], lesson["slug"])
            self.assertTrue(lesson["tasks"], lesson["slug"])
        for item in TASKS:
            task = item["task"]
            self.assertTrue(task["prompt"], task["slug"])
            self.assertTrue(task["solution"], task["slug"])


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
            self.assertContains(response, "Задачи")

    def test_tasks_have_no_answer_ui(self):
        response = self.client.get(reverse("school:lesson", args=["how-django-works"]))
        self.assertContains(response, "Расшифруйте MVT")
        self.assertNotContains(response, "<textarea")
        self.assertNotContains(response, "Решение")
        self.assertNotContains(response, "Проверить")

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
