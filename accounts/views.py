from django.shortcuts import render, redirect
from django.views import View
from django.views.generic import ListView
from .models import Account, Transaction
from .forms import TransactionForm
from django.contrib import messages

class AccountListView(ListView):
    model = Account
    template_name = 'accounts/account_list.html'
    context_object_name = 'accounts'

class TransactionCreateView(View):
    template_name = 'accounts/transaction_create.html'
    def get(self, request):
        form = TransactionForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = TransactionForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Транзакция сохранена.")
                return redirect('transactions')
            except Exception as e:
                form.add_error(None, str(e))
        return render(request, self.template_name, {'form': form})

class TransactionListView(ListView):
    model = Transaction
    template_name = 'accounts/transaction_list.html'
    context_object_name = 'transactions'
    paginate_by = 50
