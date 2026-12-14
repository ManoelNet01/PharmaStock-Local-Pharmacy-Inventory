from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Product, SyntheticSale


class ProductModelTests(SimpleTestCase):
    """Testa as regras de estoque e validade do produto."""

    def setUp(self):
        self.today = timezone.now().date()

    def make_product(self, *, quantity=10, threshold=5, expiry_date=None):
        return Product(
            name="Produto de teste",
            category="Medicamentos",
            quantity=quantity,
            expiry_date=expiry_date or self.today + timedelta(days=30),
            price=Decimal("10.00"),
            low_stock_threshold=threshold,
        )

    def test_product_with_quantity_below_threshold_is_low_stock(self):
        product = self.make_product(quantity=4, threshold=5)
        self.assertTrue(product.is_low_stock)

    def test_product_at_threshold_is_not_low_stock(self):
        product = self.make_product(quantity=5, threshold=5)
        self.assertFalse(product.is_low_stock)

    def test_expired_product_has_expired_status(self):
        product = self.make_product(expiry_date=self.today - timedelta(days=1))
        self.assertTrue(product.is_expired())
        self.assertEqual(product.status, "Expired")

    def test_product_expiring_within_seven_days_has_expiring_status(self):
        product = self.make_product(expiry_date=self.today + timedelta(days=3))
        self.assertEqual(product.days_until_expiry(), 3)
        self.assertEqual(product.status, "Expiring Soon")

    def test_product_with_good_stock_and_validity_is_fresh(self):
        product = self.make_product(quantity=10, threshold=5)
        self.assertEqual(product.status, "Fresh")


class IntelligenceDashboardTests(TestCase):
    """Testa acesso e indicadores exibidos no dashboard de inteligência."""

    def create_product_without_barcode(self, *, name, quantity, expiry_date, price, threshold=5):
        product = Product(
            name=name,
            category="Medicamentos",
            quantity=quantity,
            expiry_date=expiry_date,
            price=price,
            low_stock_threshold=threshold,
            barcode="",
        )
        # Evita gerar arquivos de código de barras, que não fazem parte destes testes.
        Product.objects.bulk_create([product])
        return Product.objects.get(pk=product.pk)

    def test_dashboard_redirects_anonymous_user(self):
        response = self.client.get(reverse("intelligence_dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_displays_stock_abc_and_monthly_sales_indicators(self):
        today = timezone.now().date()
        now = timezone.now()

        low_stock_product = self.create_product_without_barcode(
            name="Produto com estoque baixo",
            quantity=2,
            expiry_date=today + timedelta(days=60),
            price=Decimal("10.00"),
            threshold=5,
        )
        expired_product = self.create_product_without_barcode(
            name="Produto vencido",
            quantity=8,
            expiry_date=today - timedelta(days=1),
            price=Decimal("20.00"),
            threshold=5,
        )

        SyntheticSale.objects.create(
            product=low_stock_product,
            quantity=7,
            unit_price=Decimal("10.00"),
            total_price=Decimal("70.00"),
            sale_date=now,
        )
        SyntheticSale.objects.create(
            product=expired_product,
            quantity=3,
            unit_price=Decimal("10.00"),
            total_price=Decimal("30.00"),
            sale_date=now - timedelta(days=40),
        )

        user_model = get_user_model()
        admin_user = user_model.objects.create_user(
            username="dashboard_test_admin",
            password="test-password-123",
            is_staff=True,
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("intelligence_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_products"], 2)
        self.assertEqual(response.context["total_units"], 10)
        self.assertEqual(response.context["inventory_value"], Decimal("180.00"))
        self.assertEqual(response.context["low_stock_count"], 1)
        self.assertEqual(response.context["expired_count"], 1)

        # Confere a classificação ABC calculada pelo próprio dashboard.
        abc_data = response.context["abc_data"]
        self.assertEqual(len(abc_data), 2)
        self.assertEqual(abc_data[0]["product__name"], "Produto com estoque baixo")
        self.assertEqual(abc_data[0]["classe"], "A")
        self.assertEqual(abc_data[1]["classe"], "B")

        # As vendas estão em dois meses de calendário diferentes.
        monthly_sales = response.context["monthly_sales"]
        self.assertEqual(len(monthly_sales), 2)
        self.assertEqual(
            sum((item["faturamento"] for item in monthly_sales), Decimal("0.00")),
            Decimal("100.00"),
        )
        self.assertEqual(
            sum(item["numero_vendas"] for item in monthly_sales),
            2,
        )
