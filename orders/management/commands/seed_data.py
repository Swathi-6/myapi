# orders/management/commands/seed_data.py
#
# Usage: python manage.py seed_data
# Idempotent-ish: uses get_or_create on unique fields (email, sku) so re-running
# won't create duplicate customers/products, though it WILL create new orders
# each time (orders don't have a natural unique key here).

from decimal import Decimal
from django.core.management.base import BaseCommand
from orders.models import Customer, Product, Order, OrderItem


CUSTOMERS = [
    {"name": "Ravi Shankar", "email": "ravi.shankar@example.com"},
    {"name": "Priya Nair", "email": "priya.nair@example.com"},
    {"name": "James Whitfield", "email": "james.whitfield@example.com"},
    {"name": "Aiko Tanaka", "email": "aiko.tanaka@example.com"},
    {"name": "Carlos Mendes", "email": "carlos.mendes@example.com"},
]

PRODUCTS = [
    {"name": "Wireless Mechanical Keyboard", "sku": "KEY-WL-001", "price": Decimal("89.99"), "stock_quantity": 150},
    {"name": "27-inch 4K Monitor", "sku": "MON-4K-027", "price": Decimal("349.00"), "stock_quantity": 40},
    {"name": "USB-C Docking Station", "sku": "DOCK-USBC-01", "price": Decimal("129.50"), "stock_quantity": 75},
    {"name": "Ergonomic Office Chair", "sku": "CHR-ERG-100", "price": Decimal("410.00"), "stock_quantity": 20},
    {"name": "Noise Cancelling Headphones", "sku": "AUD-NC-200", "price": Decimal("199.99"), "stock_quantity": 60},
    {"name": "Standing Desk Converter", "sku": "DSK-STAND-05", "price": Decimal("225.00"), "stock_quantity": 30},
    {"name": "Webcam 1080p", "sku": "CAM-1080-03", "price": Decimal("59.99"), "stock_quantity": 200},
    {"name": "Laptop Stand Aluminum", "sku": "STAND-AL-002", "price": Decimal("34.99"), "stock_quantity": 300},
]


class Command(BaseCommand):
    help = "Seed the database with sample customers, products, and orders"

    def handle(self, *args, **options):
        customers = []
        for c in CUSTOMERS:
            obj, created = Customer.objects.get_or_create(email=c["email"], defaults={"name": c["name"]})
            customers.append(obj)
            self.stdout.write(f"{'Created' if created else 'Exists'}: {obj.name}")

        products = []
        for p in PRODUCTS:
            obj, created = Product.objects.get_or_create(
                sku=p["sku"],
                defaults={"name": p["name"], "price": p["price"], "stock_quantity": p["stock_quantity"]},
            )
            products.append(obj)
            self.stdout.write(f"{'Created' if created else 'Exists'}: {obj.name}")

        # A handful of orders, each with 1-3 line items, across different statuses
        sample_orders = [
            {"customer": customers[0], "status": "paid", "items": [(products[0], 1), (products[6], 2)]},
            {"customer": customers[1], "status": "shipped", "items": [(products[1], 1)]},
            {"customer": customers[2], "status": "pending", "items": [(products[3], 1), (products[5], 1)]},
            {"customer": customers[3], "status": "paid", "items": [(products[4], 1), (products[2], 1), (products[7], 3)]},
            {"customer": customers[4], "status": "cancelled", "items": [(products[1], 1)]},
            {"customer": customers[0], "status": "pending", "items": [(products[2], 2)]},
        ]

        for o in sample_orders:
            order = Order.objects.create(customer=o["customer"], status=o["status"], total_amount=Decimal("0"))
            total = Decimal("0")
            for product, qty in o["items"]:
                OrderItem.objects.create(order=order, product=product, quantity=qty, unit_price=product.price)
                total += product.price * qty
            order.total_amount = total
            order.save(update_fields=["total_amount"])
            self.stdout.write(f"Created Order #{order.id} for {order.customer.name} — ${total}")

        self.stdout.write(self.style.SUCCESS("Seeding complete."))