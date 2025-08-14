from django.core.management.base import BaseCommand
from accounts.models import BalanceArticle, BalanceGroup, Account
from decimal import Decimal

class Command(BaseCommand):
    help = "Create sample articles, groups and one account per group (demo data)"

    def handle(self, *args, **options):
        # Примеры статей и групп — можно расширить по Плану счётов НБКР
        assets = BalanceArticle.objects.create(name="Активы")
        liabilities = BalanceArticle.objects.create(name="Пассивы")

        # Примеры групп
        g1 = BalanceGroup.objects.create(article=assets, name="Наличные денежные средства")
        g2 = BalanceGroup.objects.create(article=assets, name="Счета клиентов")
        g3 = BalanceGroup.objects.create(article=liabilities, name="Краткосрочные кредиты")
        g4 = BalanceGroup.objects.create(article=liabilities, name="Уставной капитал")

        Account.objects.create(name="Касса", type='asset', group=g1, balance=Decimal('10000.00'))
        Account.objects.create(name="Счета клиентов", type='asset', group=g2, balance=Decimal('5000.00'))
        Account.objects.create(name="Краткосрочные кредиты", type='liability', group=g3, balance=Decimal('2000.00'))
        Account.objects.create(name="Уставной капитал", type='liability', group=g4, balance=Decimal('13000.00'))

        self.stdout.write(self.style.SUCCESS("Sample accounts created."))
