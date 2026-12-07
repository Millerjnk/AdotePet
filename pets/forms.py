from django import forms
from pets.models import Pet, Raca, RegistroMedico
from django.forms import inlineformset_factory

class PetForm(forms.ModelForm):
    class Meta:
        model = Pet
        fields = [
            'foto',
            'nome',
            'cor',
            'raca',
            'data_nascimento',
            'peso',
            'sexo',
            'porte',
            'status'
        ]

        widgets = {
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome do pet'}),
            'cor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Caramelo, Preto...'}),
            'raca': forms.Select(attrs={'class': 'form-select'}),
            'data_nascimento': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'form-control', 'type': 'date'}),            
            'peso': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Peso em kg', 'step': '0.1'}),
            'sexo': forms.Select(attrs={'class': 'form-select'}),
            'porte': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['raca'].queryset = Raca.objects.select_related('especie').order_by('especie__nome', 'nome')

    def clean_nome(self):
        nome = self.cleaned_data.get('nome')
        if nome and len(nome.strip()) < 2:
            raise forms.ValidationError('O nome do pet deve ter pelo menos 2 caracteres.')
        return nome 


class RegistroMedicoForm(forms.ModelForm):
    class Meta:
        model = RegistroMedico
        fields = [
            'tipo',
            'data',
            'descricao_outro',
            'veterinario',
            'clinica',
            'descricao'
        ]

        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-select form-select-sm'}),
            'data': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'form-control form-control-sm', 'type': 'date'}),
            'descricao_outro': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'placeholder': 'Especifique (se Outro)'}),
            'veterinario': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'placeholder': 'Nome do veterinário (opcional)'}),
            'clinica': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'placeholder': 'Clínica (opcional)'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control form-control-sm', 'rows': 2, 'placeholder': 'Detalhes do atendimento, vacina ou medicação...'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        tipo = cleaned_data.get('tipo')
        descricao_outro = cleaned_data.get('descricao_outro')

        if tipo == 'Outro':
            if not descricao_outro or not descricao_outro.strip():
                self.add_error('descricao_outro', 'Por favor, especifique o tipo do registro médico.')
        else:
            cleaned_data['descricao_outro'] = ''
        return cleaned_data


RegistroMedicoFormSet = inlineformset_factory(
    Pet,
    RegistroMedico,
    form=RegistroMedicoForm,
    extra=0,
    can_delete=True
)