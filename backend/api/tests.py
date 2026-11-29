import json
from decimal import Decimal

from django.test import TestCase

from .models import Item


class ItemQueryApiTests(TestCase):
    def setUp(self):
        self.keyboard = Item.objects.create(
            name="Mechanical Keyboard",
            category="Electronics",
            status="active",
            price=Decimal("129.99"),
            stock=15,
            description="Compact tactile keyboard with USB-C.",
        )
        self.book = Item.objects.create(
            name="Two Scoops of Django",
            category="Books",
            status="active",
            price=Decimal("49.50"),
            stock=0,
            description="Best practices for Django web apps.",
        )
        self.lamp = Item.objects.create(
            name="Desk Lamp",
            category="Home",
            status="archived",
            price=Decimal("35.00"),
            stock=4,
            description="Warm LED task lamp.",
        )

    def test_react_ui_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Basic Query Explorer")

    def test_health_endpoint(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_text_search_query(self):
        response = self.client.get("/api/items/", {"q": "django"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["results"][0]["name"], "Two Scoops of Django")

    def test_category_status_and_stock_filters(self):
        response = self.client.get(
            "/api/items/",
            {"category": "Electronics", "status": "active", "in_stock": "true"},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["results"][0]["id"], self.keyboard.id)

    def test_price_range_and_sorting(self):
        response = self.client.get(
            "/api/items/",
            {"min_price": "30", "max_price": "60", "sort": "price"},
        )
        self.assertEqual(response.status_code, 200)
        names = [item["name"] for item in response.json()["results"]]
        self.assertEqual(names, ["Desk Lamp", "Two Scoops of Django"])

    def test_create_and_delete_item(self):
        payload = {
            "name": "USB-C Hub",
            "category": "Electronics",
            "status": "draft",
            "price": 42.0,
            "stock": 8,
            "description": "7-port aluminum adapter.",
        }
        create_res = self.client.post(
            "/api/items/",
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(create_res.status_code, 201)
        created_id = create_res.json()["id"]

        delete_res = self.client.delete(f"/api/items/{created_id}/")
        self.assertEqual(delete_res.status_code, 200)
        self.assertFalse(Item.objects.filter(id=created_id).exists())
