from django import forms
from .models import AplicacaoAdocao, TermoAdocao, CronogramaVisita

def _formatar_cep(cep):
    digitos = ''.join(filter(str.isdigit, str(cep or '')))
    if len(digitos) == 8:
        return f"{digitos[:5]}-{digitos[5:]}"
    return cep

def _formatar_endereco(endereco):
    comp = f" - {endereco.complemento}" if endereco.complemento else ""
    cep = _formatar_cep(endereco.cep)
    return (
        f"{endereco.logradouro}, {endereco.numero}{comp}\n"
        f"{endereco.bairro} • {endereco.cidade}/{endereco.uf} • CEP {cep}"
    )

class AplicacaoAdocaoForm(forms.ModelForm):
    class Meta:
        model = AplicacaoAdocao
        fields = ['tipo_moradia', 'outros_animais', 'motivacao']
        widgets = {
            'tipo_moradia': forms.Select(attrs={'class': 'form-select'}),
            'outros_animais': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'motivacao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Conte por que deseja adotar este pet e como será a rotina dele:',
            }),
        }

class CronogramaVisitaForm(forms.ModelForm):
    opcao_local = forms.ChoiceField(
        label='Local do Encontro',
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = CronogramaVisita
        fields = ['data', 'horario', 'observacoes']
        widgets = {
            'data': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'horario': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'observacoes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, aplicacao=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.enderecos_map = {}
        choices = []

        if aplicacao:
            responsavel = aplicacao.pet.responsavel
            adotante = aplicacao.adotante

            end_resp = getattr(responsavel, 'endereco', None)
            if end_resp:
                nome_resp = responsavel.get_full_name() or responsavel.username
                texto_resp = _formatar_endereco(end_resp)
                linha_unica_resp = texto_resp.replace('\n', ' - ')
                self.enderecos_map['responsavel'] = f"Endereço do Responsável: {linha_unica_resp}"
                choices.append(('responsavel', f"Endereço do Responsável ({nome_resp})\n{texto_resp}"))

            end_adot = getattr(adotante, 'endereco', None)
            if end_adot:
                nome_adot = adotante.get_full_name() or adotante.username
                texto_adot = _formatar_endereco(end_adot)
                linha_unica_adot = texto_adot.replace('\n', ' - ')
                self.enderecos_map['adotante'] = f"Endereço do Adotante: {linha_unica_adot}"
                choices.append(('adotante', f"Endereço do Adotante ({nome_adot})\n{texto_adot}"))

        self.fields['opcao_local'].choices = choices

        if not self.is_bound and choices:
            self.initial['opcao_local'] = choices[0][0]

    def clean(self):
        cleaned_data = super().clean()
        opcao = cleaned_data.get('opcao_local')

        if opcao in self.enderecos_map:
            cleaned_data['local_final'] = self.enderecos_map[opcao][:100]
        else:
            self.add_error('opcao_local', 'Selecione um endereço válido para a visita.')

        return cleaned_data

    def save(self, commit=True):
        visita = super().save(commit=False)
        visita.local = self.cleaned_data['local_final']
        if commit:
            visita.save()
        return visita


class TermoAdocaoForm(forms.ModelForm):
    class Meta:
        model = TermoAdocao
        fields = ['termos_aceitos', 'observacoes']
        widgets = {
            'termos_aceitos': forms.CheckboxInput(attrs={'class': 'form-check-input', 'required': True}),
            'observacoes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }