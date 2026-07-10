# orders/views.py

from rest_framework import viewsets
from .models import Customer, Product, Order
from .serializers import CustomerSerializer, ProductSerializer, OrderSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by("-created_at")
    serializer_class = CustomerSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("name")
    serializer_class = ProductSerializer


class OrderViewSet(viewsets.ModelViewSet):
    # select_related pulls the Customer via SQL JOIN in the same query (Phase 7 concept)
    # prefetch_related pulls items + their products in a second, batched query
    # Avoids the N+1 problem from day one instead of retrofitting it later.
    queryset = (
        Order.objects.select_related("customer")
        .prefetch_related("items__product")
        .order_by("-created_at", "-id")
    )
    serializer_class = OrderSerializer