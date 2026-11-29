from decimal import Decimal

from django.core.management.base import BaseCommand

from api.models import Item

SAMPLE_ITEMS = [
    {
        "name": "Mechanical Keyboard",
        "category": "Electronics",
        "status": "active",
        "price": Decimal("129.99"),
        "stock": 14,
        "description": "75% wireless mechanical keyboard with tactile switches.",
    },
    {
        "name": "Ergonomic Laptop Stand",
        "category": "Office",
        "status": "active",
        "price": Decimal("44.50"),
        "stock": 22,
        "description": "Adjustable aluminum riser for 13 to 17 inch laptops.",
    },
    {
        "name": "Two Scoops of Django",
        "category": "Books",
        "status": "active",
        "price": Decimal("49.00"),
        "stock": 7,
        "description": "Practical patterns and best practices for Django projects.",
    },
    {
        "name": "React Design Patterns",
        "category": "Books",
        "status": "draft",
        "price": Decimal("39.95"),
        "stock": 0,
        "description": "Component composition, hooks, and state management guide.",
    },
    {
        "name": "27-inch 4K Monitor",
        "category": "Electronics",
        "status": "active",
        "price": Decimal("349.00"),
        "stock": 5,
        "description": "IPS display with USB-C power delivery and thin bezels.",
    },
    {
        "name": "Noise-Canceling Headphones",
        "category": "Electronics",
        "status": "active",
        "price": Decimal("199.00"),
        "stock": 0,
        "description": "Over-ear Bluetooth headphones with 30-hour battery life.",
    },
    {
        "name": "Minimalist Desk Lamp",
        "category": "Home",
        "status": "active",
        "price": Decimal("34.00"),
        "stock": 19,
        "description": "Dimmable LED lamp with warm and cool color modes.",
    },
    {
        "name": "Standing Desk Mat",
        "category": "Office",
        "status": "archived",
        "price": Decimal("54.00"),
        "stock": 3,
        "description": "Anti-fatigue cushioned mat for standing workstations.",
    },
    {
        "name": "API Testing Toolkit License",
        "category": "Software",
        "status": "active",
        "price": Decimal("29.00"),
        "stock": 100,
        "description": "Annual single-seat license for local REST and GraphQL testing.",
    },
    {
        "name": "Ceramic Pour-Over Kettle",
        "category": "Home",
        "status": "draft",
        "price": Decimal("62.50"),
        "stock": 9,
        "description": "Gooseneck kettle designed for steady pour-over brewing.",
    },
]


class Command(BaseCommand):
    help = "Seed the database with sample items for querying."

    def handle(self, *args, **options):
        created = 0
        for entry in SAMPLE_ITEMS:
            _, was_created = Item.objects.get_or_create(
                name=entry["name"],
                defaults=entry,
            )
            if was_created:
                created += 1

        self.stdout.write(
            self.style.SUCCESS(f"Seeded {created} new item(s). Total: {Item.objects.count()}.")
        )
