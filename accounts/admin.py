from django.contrib import admin
from .models import BalanceArticle, BalanceGroup, Account, Transaction

@admin.register(BalanceArticle)
class BalanceArticleAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(BalanceGroup)
class BalanceGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'article')

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ('number', 'name', 'type', 'group', 'balance')
    readonly_fields = ('balance',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'description', 'amount', 'debit_account', 'credit_account')
    readonly_fields = ('date',)
