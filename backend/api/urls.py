from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health, name="health"),
    path("items/", views.items_collection, name="items-collection"),
    path("items/<int:item_id>/", views.item_detail, name="item-detail"),
]
