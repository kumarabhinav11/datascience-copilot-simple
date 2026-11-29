from django.db import models


class Item(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("draft", "Draft"),
        ("archived", "Archived"),
    ]

    name = models.CharField(max_length=120)
    category = models.CharField(max_length=60)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "id"]

    def __str__(self):
        return f"{self.name} ({self.category})"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "status": self.status,
            "price": float(self.price),
            "stock": self.stock,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
        }
