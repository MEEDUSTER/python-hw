from django.test import TestCase


class CabinetTests(TestCase):
    def accept(self):
        self.client.cookies["accepted_rules"] = "yes"

    def test_rules_redirect(self):
        response = self.client.get("/statistics/")
        self.assertRedirects(response, "/rules/")
        response = self.client.post("/rules/")
        self.assertEqual(response.cookies["accepted_rules"].value, "yes")
        self.assertEqual(self.client.get("/statistics/").status_code, 200)

    def test_visit_count(self):
        self.accept()
        self.client.get("/")
        self.assertEqual(self.client.cookies["visit_count"].value, "1")
        self.client.get("/")
        self.client.get("/statistics/")
        self.assertEqual(self.client.cookies["visit_count"].value, "3")
        self.assertEqual(self.client.cookies["visit_count"]["max-age"], 30 * 24 * 60 * 60)

    def test_name_cookie(self):
        self.accept()
        response = self.client.post("/", {"name": "Андрій"})
        self.assertEqual(response.cookies["user_name"]["max-age"], 7 * 24 * 60 * 60)
        response = self.client.get("/")
        self.assertContains(response, "Вітаємо, Андрій! Радий знову вас бачити!")
        self.client.post("/forget/")
        self.assertContains(self.client.get("/"), "Як вас звати?")

    def test_rate_limit(self):
        self.accept()
        for i in range(10):
            self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/").status_code, 429)

    def test_language_and_theme(self):
        self.accept()
        self.client.get("/lang/en/?next=/statistics/")
        response = self.client.get("/statistics/")
        self.assertContains(response, "Total visits")
        self.client.get("/theme/dark/")
        self.assertContains(self.client.get("/statistics/"), "theme-dark")

    def test_last_visit(self):
        self.accept()
        self.assertContains(self.client.get("/statistics/"), "це перше відвідування")
        self.assertIn("last_visit", self.client.cookies)
        self.assertNotContains(self.client.get("/statistics/"), "це перше відвідування")
