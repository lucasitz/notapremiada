from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Contribuinte

class ContribuinteCreationForm(UserCreationForm):
    class Meta:
        model = Contribuinte
        fields = ('email', 'cpf_cnpj', 'first_name', 'last_name', 'telefone', 'endereco', 'numero', 'bairro', 'cidade', 'estado')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['cpf_cnpj'].widget.attrs.update({
            'placeholder': '000.000.000-00',
            'maxlength': '19'
        })
        self.fields['telefone'].widget.attrs.update({'placeholder': '(00) 00000-0000'})
        
    def clean_cpf_cnpj(self):
        cpf_cnpj = self.cleaned_data['cpf_cnpj']
        return ''.join(filter(str.isdigit, cpf_cnpj))

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email # Force username to be email
        if commit:
            user.save()
        return user

class ContribuinteChangeForm(forms.ModelForm):
    class Meta:
        model = Contribuinte
        fields = ('first_name', 'last_name', 'email', 'cpf_cnpj', 'telefone', 'endereco', 'numero', 'bairro', 'cidade', 'estado')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['cpf_cnpj'].widget.attrs.update({
            'placeholder': '000.000.000-00',
            'maxlength': '19'
        })
        self.fields['telefone'].widget.attrs.update({'placeholder': '(00) 00000-0000'})

    def clean_cpf_cnpj(self):
        cpf_cnpj = self.cleaned_data['cpf_cnpj']
        return ''.join(filter(str.isdigit, cpf_cnpj))
