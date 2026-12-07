from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.views.decorators.http import require_POST
from pets.models import Pet
from .forms import AplicacaoAdocaoForm, CronogramaVisitaForm
from .models import AplicacaoAdocao, CronogramaVisita, TermoAdocao
from .emails import notificarStatusAdocao, notificarSolicitacao, notificarVisita, notificarCancelamento

@login_required
def solicitar_adocao(request, pet_pk):
    pet = get_object_or_404(Pet, pk = pet_pk)

    if pet.responsavel == request.user:
        messages.error(request, 'Você não pode solicitar a adoção de um pet cadastrado por você.')
        return redirect('detalhe_pet', pk= pet.pk)
    
    if pet.status == 'C':
        messages.warning(request, ('Este pet já foi adotado.'))
        return redirect('detalhe_pet', pk= pet.pk)

    if pet.status != 'D':
        messages.warning(request, ('Este pet já está com um processo de adoção em andamento.'))
        return redirect('detalhe_pet', pk= pet.pk)

    aplicacao_existente = AplicacaoAdocao.objects.filter(pet=pet, adotante= request.user, status__in = ['P', 'A']).first()

    if aplicacao_existente:
        messages.info(request, 'Você já possui uma solicitação registrada para este pet.')
        return redirect('minhas_adocoes')

    if request.method == 'POST':
        form = AplicacaoAdocaoForm(request.POST)
        if form.is_valid():
            aplicacao = form.save(commit=False)
            aplicacao.pet = pet
            aplicacao.adotante = request.user
            aplicacao.data_solicitacao = date.today()
            aplicacao.status = 'P'
            aplicacao.save()

            if pet.status == 'D':
                pet.status = 'A'
                pet.save()
            notificarSolicitacao(aplicacao)
            messages.success(request, 'Solicitação de adoção enviada com sucesso!')
            return redirect('minhas_adocoes')

    else:
        form = AplicacaoAdocaoForm()

    return render(request, 'adocoes/solicitar_adocao.html', {'form': form, 'pet': pet})

@login_required
def minhas_adocoes(request):
    solicitacoes_feitas = AplicacaoAdocao.objects.filter(adotante=request.user).select_related('pet')
    solicitacoes_recebidas = AplicacaoAdocao.objects.none()

    if request.user.tipo_usuario == 'R' or request.user.is_staff:
        solicitacoes_recebidas = AplicacaoAdocao.objects.filter(pet__responsavel= request.user).select_related('pet', 'adotante')

    return render(request, 'adocoes/minhas_adocoes.html',{'solicitacoes_feitas': solicitacoes_feitas, 'solicitacoes_recebidas': solicitacoes_recebidas})

@login_required
def agendar_visita(request, aplicacao_pk):
    aplicacao = get_object_or_404(
        AplicacaoAdocao.objects.select_related('pet__responsavel__endereco', 'adotante__endereco'),
        pk=aplicacao_pk,
    )

    if aplicacao.pet.responsavel != request.user and not request.user.is_staff:
        raise PermissionDenied('Apenas o responsável pelo pet pode agendar visitas.')

    if request.method == 'POST':
        form = CronogramaVisitaForm(request.POST, aplicacao=aplicacao)
        if form.is_valid():
            visita = form.save(commit=False)
            visita.aplicacao = aplicacao
            visita.save()
            notificarVisita(visita)
            messages.success(request, 'Visita agendada com sucesso!')
            return redirect('minhas_adocoes')
    else:
        form = CronogramaVisitaForm(aplicacao=aplicacao)

    return render(request, 'adocoes/agendar_visita.html', {'form': form, 'aplicacao': aplicacao})

@login_required
def  lista_visitas(request):
    visitas = CronogramaVisita.objects.filter(aplicacao__adotante = request.user) | CronogramaVisita.objects.filter(aplicacao__pet__responsavel = request.user)
    visitas = visitas.distinct().select_related('aplicacao__pet', 'aplicacao__adotante')
    return render(request, 'adocoes/lista_visitas.html', {'visitas': visitas})

@login_required
@require_POST
def atualizar_status_aplicacao(request, aplicacao_pk, novo_status):
    if novo_status not in ['A', 'R', 'C']:
        raise PermissionDenied()

    aplicacao = get_object_or_404(AplicacaoAdocao, pk=aplicacao_pk)
    pet = aplicacao.pet
    eh_responsavel = pet.responsavel == request.user or request.user.is_staff
    eh_adotante = aplicacao.adotante == request.user

    if novo_status == 'C' and not (eh_adotante or eh_responsavel):
        raise PermissionDenied()
    if novo_status in ['A', 'R'] and not eh_responsavel:
        raise PermissionDenied()

    if aplicacao.status != 'P':
        messages.warning(request, 'Esta solicitação já foi finalizada e não pode mais ser alterada.')
        return redirect('minhas_adocoes')

    outras_rejeitadas = []

    with transaction.atomic():
        aplicacao.status = novo_status
        aplicacao.save()

        if novo_status == 'A':
            pet.status = 'C'
            pet.save()

            outras_pendentes = list(
                AplicacaoAdocao.objects.filter(pet=pet, status='P')
                .exclude(pk=aplicacao.pk)
                .select_related('adotante', 'pet')
            )

            for outra in outras_pendentes:
                outra.status = 'R'
                outras_rejeitadas.append(outra)

            AplicacaoAdocao.objects.filter(pet=pet, status='P').exclude(pk=aplicacao.pk).update(status='R')
            CronogramaVisita.objects.filter(aplicacao__pet=pet, status='A').exclude(aplicacao=aplicacao).update(status='C')

            TermoAdocao.objects.get_or_create(
                aplicacao=aplicacao,
                defaults={
                    'responsavel': pet.responsavel,
                    'data_adocao': date.today(),
                    'termos_aceitos': True,
                },
            )
            messages.success(request, f'Adoção de {pet.nome} aprovada! Termo de adoção registrado.')

        elif novo_status in ['R', 'C']:
            aplicacao.visitas.filter(status='A').update(status='C')
            ainda_tem_ativas = AplicacaoAdocao.objects.filter(pet=pet, status__in=['P', 'A']).exists()

            if not ainda_tem_ativas:
                pet.status = 'D'
                pet.save()
            messages.info(request, 'Status da solicitação atualizado.')

    if novo_status in ['A', 'R']:
        notificarStatusAdocao(aplicacao)
        for outra in outras_rejeitadas:
            notificarStatusAdocao(outra)
    elif novo_status == 'C' and eh_adotante:
        notificarCancelamento(aplicacao)
    return redirect('minhas_adocoes')


@login_required
def ver_termo_adocao(request, aplicacao_pk):
    aplicacao =  get_object_or_404(AplicacaoAdocao.objects.select_related('pet', 'adotante', 'pet__responsavel'), pk=aplicacao_pk, status= 'A')

    if(request.user != aplicacao.adotante and request.user != aplicacao.pet.responsavel and not request.user.is_staff):
        raise PermissionDenied('Você não tem permissão para visualizar este termo.')
    termo, _ = TermoAdocao.objects.get_or_create(
        aplicacao = aplicacao, 
        defaults={
            'responsavel': aplicacao.pet.responsavel,
            'data_adocao': date.today(),
            'termos_aceitos': True,
        }
    )

    return render(request, 'adocoes/termo_adocao.html', {'termo': termo, 'aplicacao': aplicacao})

@login_required
@require_POST
def excluir_aplicacao(request, aplicacao_pk):
    aplicacao = get_object_or_404(AplicacaoAdocao, pk=aplicacao_pk, adotante=request.user)

    if aplicacao.status not in ['C', 'R']:
        messages.warning(request, 'Apenas solicitações canceladas ou rejeitadas podem ser removidas do histórico.')
        return redirect('minhas_adocoes')

    with transaction.atomic():
        aplicacao.visitas.all().delete()
        aplicacao.delete()

    messages.success(request, 'Solicitação removida do seu histórico')
    return redirect('minhas_adocoes')
