from django.urls import path
from .views import AccountListView, TransactionCreateView, TransactionListView

urlpatterns = [
    path('accounts/', AccountListView.as_view(), name='account_list'),
    path('transactions/new/', TransactionCreateView.as_view(), name='transaction_new'),
    path('transactions/', TransactionListView.as_view(), name='transactions'),
]
