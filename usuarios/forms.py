from django import forms
from .models import Usuario, Endereco
from django.contrib.auth.forms import UserCreationForm

class UsuarioCadastroForm(UserCreationForm):
    first_name = forms.CharField(
        label = 'Nome',
        required= True,
        error_messages={'required': 'Por favor, informe seu nome'},
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Seu primeiro nome'})
    )

    last_name = forms.CharField(
        label= 'Sobrenome',
        required= True,
        error_messages={'required': 'Por favor, informe seu sobrenome'},
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Seu sobrenome"})
    )

    email = forms.EmailField(
        label= 'E-mail',
        required= True,
        error_messages={'required': 'Por favor, informe seu e-mail', 'invalid': "Informe um endereço de e-mail válido"},
        widget= forms.EmailInput(attrs={'class': 'form-control', 'placeholder': "Seu e-mail"})
    )

    telefone = forms.CharField(
        label= 'Telefone',
        required=True,
        error_messages={'required': 'Por favor, informe seu telefone'},
        widget= forms.TextInput(attrs={'class': 'form-control', 'placeholder': '(00) 00000-0000'})
    )

    class Meta: 
        model = Usuario
        fields = [
            'tipo_usuario',
            'first_name',
            'last_name',
            'username',
            'email',
            'telefone'
        ]
        widgets = {
            'tipo_usuario': forms.Select(attrs={'class': 'form-select'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome de usuário'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Digite sua senha'}),
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirme sua senha'})

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Já existe uma conta cadastrada com este e-mail.')
        return email

class EnderecoForm(forms.ModelForm):
    class Meta:
        model = Endereco
        fields = [
            'cep',
            'logradouro',
            'numero',
            'bairro',
            'complemento',
            'cidade',
            'uf',
        ]
        widgets ={
            'cep' : forms.TextInput(attrs={'class': 'form-control', 'placeholder': '00000-000'}),
            'logradouro' : forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Rua, Avenida, etc.'}),
            'numero' : forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nº'}),
            'bairro' : forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Bairro'}),
            'complemento' : forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apto, Bloco (opcional)'}),
            'cidade' : forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cidade'}),
            'uf' : forms.TextInput(attrs={'class': 'form-control text-uppercase','maxlength': '2' ,'placeholder': 'PE'}),
        }
        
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

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if Usuario.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Este e-mail já está em uso por outro usuário.')
        return email