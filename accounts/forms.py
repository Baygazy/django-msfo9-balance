from django import forms
from .models import Transaction, Account

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['debit_account', 'credit_account', 'amount', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows':2}),
        }

    def clean(self):
        cleaned = super().clean()
        debit = cleaned.get('debit_account')
        credit = cleaned.get('credit_account')
        amount = cleaned.get('amount')
        if not debit or not credit:
            raise forms.ValidationError("Выберите оба счета: дебет и кредит.")
        if amount is None or amount <= 0:
            raise forms.ValidationError("Введите положительную сумму.")
        return cleaned
