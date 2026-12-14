
from datetime import timedelta
from decimal import Decimal
import random

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from inventory.models import (
    Product,
    SyntheticSale,
    SyntheticStockMovement,
)


class Command(BaseCommand):
    help = "Gera 12 meses de vendas e movimentações sintéticas."

    @transaction.atomic
    def handle(self, *args, **options):
        # Evita duplicar o conjunto de dados.
        if SyntheticSale.objects.exists() or SyntheticStockMovement.objects.exists():
            self.stdout.write(
                self.style.WARNING(
                    "Já existem dados sintéticos. Nenhum registro foi criado."
                )
            )
            return

        products = list(Product.objects.all().order_by("id"))

        if not products:
            self.stdout.write(self.style.ERROR("Nenhum produto cadastrado."))
            return

        random.seed(42)

        today = timezone.localdate()
        start_date = today - timedelta(days=365)

        # Diferentes padrões de procura para cada produto.
        demand_weights = [
            random.uniform(0.5, 2.0) for _ in products
        ]

        # 20 transações diárias, em média.
        total_sales = 0
        total_movements = 0

        for day_offset in range(365):
            current_date = start_date + timedelta(days=day_offset)

            daily_sales = random.randint(15, 25)

            for _ in range(daily_sales):
                product = random.choices(
                    products,
                    weights=demand_weights,
                    k=1
                )[0]

                quantity = random.choices(
                    [1, 2, 3, 4, 5],
                    weights=[40, 30, 15, 10, 5],
                    k=1
                )[0]

                # Variação moderada de preço.
                variation = Decimal(
                    str(random.uniform(0.95, 1.05))
                )
                unit_price = (
                    product.price * variation
                ).quantize(Decimal("0.01"))

                total_price = unit_price * quantity

                sale_time = timezone.make_aware(
                    timezone.datetime.combine(
                        current_date,
                        timezone.datetime.min.time()
                    )
                ) + timedelta(
                    seconds=random.randint(8 * 3600, 20 * 3600)
                )

                SyntheticSale.objects.create(
                    product=product,
                    quantity=quantity,
                    unit_price=unit_price,
                    total_price=total_price,
                    sale_date=sale_time,
                )

                total_sales += 1

            # Simula reposições semanais, sem alterar Product.quantity.
            if day_offset % 7 == 0:
                for product in products:
                    if random.random() < 0.35:
                        replenishment = random.randint(10, 40)

                        movement_time = timezone.make_aware(
                            timezone.datetime.combine(
                                current_date,
                                timezone.datetime.min.time()
                            )
                        ) + timedelta(hours=9)

                        SyntheticStockMovement.objects.create(
                            product=product,
                            movement_type="IN",
                            quantity=replenishment,
                            movement_date=movement_time,
                            description="Reposição simulada",
                        )

                        total_movements += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Histórico criado: {total_sales} vendas e "
                f"{total_movements} movimentações."
            )
        )
