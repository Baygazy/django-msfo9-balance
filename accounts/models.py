import random
from decimal import Decimal
from django.db import models, transaction
from django.core.exceptions import ValidationError

ACCOUNT_TYPE_CHOICES = [
    ('asset', 'Актив'),
    ('liability', 'Пассив'),
    ('both', 'Активно-пассивный'),
]

def generate_account_number():
    # 10 digits, уникально
    while True:
        num = str(random.randint(10**9, 10**10 - 1))
        if not Account.objects.filter(number=num).exists():
            return num

class BalanceArticle(models.Model):
    """Статья бухгалтерского баланса (высокий уровень)"""
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name

class BalanceGroup(models.Model):
    """Балансовая группа (средний уровень)"""
    article = models.ForeignKey(BalanceArticle, on_delete=models.CASCADE, related_name='groups')
    name = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.article} / {self.name}"

class Account(models.Model):
    """Счёт"""
    number = models.CharField(max_length=10, unique=True, default=generate_account_number)
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=10, choices=ACCOUNT_TYPE_CHOICES)
    group = models.ForeignKey(BalanceGroup, on_delete=models.PROTECT, related_name='accounts')
    balance = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"{self.number} — {self.name}"

class Transaction(models.Model):
    """Транзакция: один дебет, один кредит, одна сумма"""
    date = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)
    debit_account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name='debits')
    credit_account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name='credits')
    amount = models.DecimalField(max_digits=20, decimal_places=2)

    class Meta:
        ordering = ['-date']

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Сумма должна быть положительной.")
        if not self.debit_account or not self.credit_account:
            raise ValidationError("Оба счета (дебет и кредит) должны быть выбраны.")
        # optionally prevent self-transfer:
        # if self.debit_account == self.credit_account:
        #     raise ValidationError("Дебет и кредит не могут быть одним и тем же счетом.")

    def apply_amount_to_account(self, account: Account, is_debit: bool):
        """
        Применяем amount к account в зависимости от типа и того, дебет это или кредит.
        Правила (стандартное поведение):
        - Актив: дебет увеличивает, кредит уменьшает
        - Пассив: дебет уменьшает, кредит увеличивает
        - Активно-пассивный: будем трактовать как актив в дебете и как актив в кредите (упрощение)
        """
        if account.type == 'asset' or account.type == 'both':
            # активное поведение
            if is_debit:
                account.balance += self.amount
            else:
                account.balance -= self.amount
        elif account.type == 'liability':
            # пассивное поведение
            if is_debit:
                account.balance -= self.amount
            else:
                account.balance += self.amount
        else:
            raise ValidationError("Неизвестный тип счета.")

    def save(self, *args, **kwargs):
        # Не разрешаем правку существующей транзакции: для простоты — только создание
        is_new = self._state.adding
        self.full_clean()
        if not is_new:
            # Для безопасности не позволяем менять уже созданные транзакции.
            raise ValidationError("Редактирование транзакций не поддерживается. Создайте корректирующую транзакцию.")
        with transaction.atomic():
            # Блокировка строк для одновременных операций
            debit_acc = Account.objects.select_for_update().get(pk=self.debit_account.pk)
            credit_acc = Account.objects.select_for_update().get(pk=self.credit_account.pk)

            # Применяем изменения
            # Дебет: увеличивает/уменьшает в зависимости от типа
            # Кредит: наоборот
            # Используем helper
            # Сначала сохраним модель транзакции (чтобы получить id) - но применяем балансы синхронно в одной транзакции
            super().save(*args, **kwargs)

            # обновляем балансы объектов, затем сохраняем
            # Применить дебет
            if debit_acc.pk == credit_acc.pk:
                # случай, если один и тот же счёт указан — эффект должен быть нейтральным,
                # чтобы не нарушить логику. Но мы все равно применим и вернём к прежнему значению.
                # Чтобы избежать двукратного применения, ничего не меняем.
                pass
            else:
                # применяем изменения к копиям
                self.apply_amount_to_account(debit_acc, is_debit=True)
                self.apply_amount_to_account(credit_acc, is_debit=False)

                # сохранить
                debit_acc.save()
                credit_acc.save()
