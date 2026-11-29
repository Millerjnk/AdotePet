from django import forms
from .models import AplicacaoAdocao, TermoAdocao, CronogramaVisita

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
    class Meta:
        model = CronogramaVisita
        fields = ['data', 'horario', 'local', 'observacoes']
        widgets = {
            'data': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'horario': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'local': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Endereço ou ponto de encontro'}),
            'observacoes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class TermoAdocaoForm(forms.ModelForm0):
    class Meta:
        model = TermoAdocao
        fields = ['termos_aceitos', 'observacoes']
        widgets = {
            'termos_aceitos': forms.CheckboxInput(attrs={'class': 'form-check-input', 'required': True}),
            'observacoes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }