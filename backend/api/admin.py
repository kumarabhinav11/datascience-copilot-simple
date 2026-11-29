from django.contrib import admin
from .models import Item


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "category", "status", "price", "stock", "created_at")
    list_filter = ("category", "status")
    search_fields = ("name", "description", "category")
