from django import forms
from .models import Usuario

class UsuarioForm(forms.ModelForm):
    
    first_name = forms.CharField(
        label='Nome',
        required=True,
        error_messages={
            'required': 'Por favor, informe seu nome.'
        },
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    last_name = forms.CharField(
        label='Sobrenome',
        required=True,
        error_messages={
            'required': 'Por favor, informe seu sobrenome.'
        },
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    email = forms.EmailField(
        label='E-mail',
        required=True,
        error_messages={
            'required': 'Por favor, informe seu e-mail.',
            'invalid': 'Informe um endereço de e-mail válido.'
        },
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    telefone = forms.CharField(
        label='Telefone',
        required=True,
        error_messages={
            'required': 'Por favor, informe seu telefone.'
        },
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Usuario

        fields = [
            'first_name',
            'last_name',
            'email',
            'telefone',
        ]