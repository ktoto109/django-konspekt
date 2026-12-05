from django.test import TestCase
from django.urls import reverse

from .content import LEVELS, LESSONS, TASKS


class ContentTests(TestCase):
    def test_counts_are_consistent(self):
        self.assertGreater(len(LEVELS), 0)
        self.assertEqual(
            len(LESSONS), sum(len(module["lessons"]) for module in LEVELS)
        )
        self.assertEqual(
            len(TASKS),
            sum(
                len(lesson["tasks"])
                for module in LEVELS
                for lesson in module["lessons"]
            ),
        )

    def test_content_is_filled(self):
        for item in LESSONS:
            lesson = item["lesson"]
            self.assertTrue(lesson["theory"], lesson["slug"])
            self.assertTrue(lesson["tasks"], lesson["slug"])
        for item in TASKS:
            task = item["task"]
            self.assertTrue(task["title"], task["slug"])
            self.assertTrue(task["prompt"], task["slug"])

    def test_lesson_slugs_are_unique(self):
        slugs = [item["lesson"]["slug"] for item in LESSONS]
        self.assertEqual(len(slugs), len(set(slugs)))


class PageTests(TestCase):
    def test_home_is_django_tab(self):
        response = self.client.get(reverse("school:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django: коротко и по делу")

    def test_topic_tabs(self):
        cases = [
            ("school:react", "React: коротко и по делу", "React: основы"),
            ("school:next", "Next.js: коротко и по делу", "Next.js: App Router"),
            ("school:sql", "SQL: коротко и по делу", "SQL: основы"),
        ]
        for url_name, heading, module_title in cases:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200, url_name)
            self.assertContains(response, heading)
            self.assertContains(response, module_title)
            self.assertContains(response, 'class="active"', html=False)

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

    def test_quiz_is_rendered(self):
        item = next(
            row for row in LESSONS if row["lesson"]["slug"] == "how-django-works"
        )
        question = item["lesson"]["quiz"][0]
        response = self.client.get(
            reverse("school:lesson", args=["how-django-works"])
        )
        self.assertContains(response, "Проверь себя")
        self.assertContains(response, question["q"])
        self.assertContains(response, question["options"][question["answer"]])

    def test_practice(self):
        response = self.client.get(reverse("school:practice"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Все задачи")
        self.assertEqual(len(response.context["groups"]), len(LESSONS))

    def test_unknown_lesson(self):
        response = self.client.get(reverse("school:lesson", args=["no-such-lesson"]))
        self.assertEqual(response.status_code, 404)

    def test_robots(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Disallow: /admin/", response.content.decode())
