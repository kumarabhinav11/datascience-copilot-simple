import json
from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from .models import Item

ALLOWED_SORTS = {
    "name": "name",
    "-name": "-name",
    "price": "price",
    "-price": "-price",
    "stock": "stock",
    "-stock": "-stock",
    "created_at": "created_at",
    "-created_at": "-created_at",
}

ALLOWED_STATUSES = {choice[0] for choice in Item.STATUS_CHOICES}


def _parse_decimal(raw_value, field_name):
    if raw_value in (None, ""):
        return None
    try:
        return Decimal(str(raw_value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"Invalid decimal value for '{field_name}'.")


@require_GET
def react_app(request):
    return render(request, "api/index.html")


@require_GET
def health(request):
    return JsonResponse({"status": "ok"})


@csrf_exempt
@require_http_methods(["GET", "POST"])
def items_collection(request):
    if request.method == "GET":
        return _query_items(request)
    return _create_item(request)


def _query_items(request):
    queryset = Item.objects.all()

    q = (request.GET.get("q") or "").strip()
    if q:
        queryset = queryset.filter(
            Q(name__icontains=q)
            | Q(description__icontains=q)
            | Q(category__icontains=q)
        )

    category = (request.GET.get("category") or "").strip()
    if category and category.lower() != "all":
        queryset = queryset.filter(category__iexact=category)

    status = (request.GET.get("status") or "").strip().lower()
    if status and status != "all":
        if status not in ALLOWED_STATUSES:
            return JsonResponse({"error": "Invalid status filter."}, status=400)
        queryset = queryset.filter(status=status)

    try:
        min_price = _parse_decimal(request.GET.get("min_price"), "min_price")
        max_price = _parse_decimal(request.GET.get("max_price"), "max_price")
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    if min_price is not None:
        queryset = queryset.filter(price__gte=min_price)
    if max_price is not None:
        queryset = queryset.filter(price__lte=max_price)

    in_stock = (request.GET.get("in_stock") or "").strip().lower()
    if in_stock in {"true", "1", "yes"}:
        queryset = queryset.filter(stock__gt=0)

    sort_param = (request.GET.get("sort") or "-created_at").strip()
    order_field = ALLOWED_SORTS.get(sort_param, "-created_at")
    queryset = queryset.order_by(order_field, "id")

    categories = list(
        Item.objects.order_by("category")
        .values_list("category", flat=True)
        .distinct()
    )

    results = [item.to_dict() for item in queryset]
    return JsonResponse(
        {
            "count": len(results),
            "total_count": Item.objects.count(),
            "categories": categories,
            "sort": order_field,
            "results": results,
        }
    )


def _create_item(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    name = str(payload.get("name", "")).strip()
    category = str(payload.get("category", "")).strip()
    status = str(payload.get("status", "active")).strip().lower()
    description = str(payload.get("description", "")).strip()

    if not name or not category:
        return JsonResponse(
            {"error": "Fields 'name' and 'category' are required."},
            status=400,
        )

    if status not in ALLOWED_STATUSES:
        return JsonResponse(
            {"error": f"Status must be one of: {', '.join(sorted(ALLOWED_STATUSES))}."},
            status=400,
        )

    try:
        price = _parse_decimal(payload.get("price"), "price")
        if price is None or price < 0:
            raise ValueError("Field 'price' must be a non-negative number.")
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    try:
        stock = int(payload.get("stock", 0))
        if stock < 0:
            raise ValueError
    except (TypeError, ValueError):
        return JsonResponse(
            {"error": "Field 'stock' must be a non-negative integer."},
            status=400,
        )

    item = Item.objects.create(
        name=name,
        category=category,
        status=status,
        price=price,
        stock=stock,
        description=description,
    )
    return JsonResponse(item.to_dict(), status=201)


@csrf_exempt
@require_http_methods(["DELETE"])
def item_detail(request, item_id):
    deleted_count, _ = Item.objects.filter(id=item_id).delete()
    if deleted_count == 0:
        return JsonResponse({"error": "Item not found."}, status=404)
    return JsonResponse({"deleted": item_id})
