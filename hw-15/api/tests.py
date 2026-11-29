from rest_framework.test import APITestCase
from rest_framework import status

from .models import Category


class CategoryTests(APITestCase):

    def setUp(self):
        self.category = Category.objects.create(name="Телефони")

    def test_list(self):
        response = self.client.get("/api/categories/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_create(self):
        response = self.client.post("/api/categories/", {"name": "Ноутбуки"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Category.objects.count(), 2)

    def test_create_without_name(self):
        response = self.client.post("/api/categories/", {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_one(self):
        response = self.client.get(f"/api/categories/{self.category.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["name"], "Телефони")

    def test_update(self):
        response = self.client.put(f"/api/categories/{self.category.id}/", {"name": "Смартфони"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.category.refresh_from_db()
        self.assertEqual(self.category.name, "Смартфони")

    def test_delete(self):
        response = self.client.delete(f"/api/categories/{self.category.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        response = self.client.get(f"/api/categories/{self.category.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
