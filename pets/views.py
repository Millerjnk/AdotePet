from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from .forms import PetForm, RegistroMedicoFormSet
from .models import Pet, RegistroMedico

User = get_user_model()


def lista_pets(request):
    query = request.GET.get('q', '')
    especie_id = request.GET.get('especie', '')
    porte = request.GET.get('porte', '')
    sexo = request.GET.get('sexo', '')

    pets = (
        Pet.objects.filter(status='D')
        .select_related('raca', 'raca__especie')
        .order_by('-id')
    ) 

    if query:
        pets = pets.filter(nome__icontains=query)
    if especie_id:
        pets = pets.filter(raca__especie=especie_id)
    if porte:
        pets = pets.filter(porte=porte)
    if sexo:
        pets = pets.filter(sexo=sexo)

    paginator = Paginator(pets, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'porte_selecionado': porte,
        'sexo_selecionado': sexo,
    }

    return render(request, 'pets/lista_pets.html', context)


def detalhe_pet(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    r_medicos = RegistroMedico.objects.filter(pet=pet)

    pode_gerenciar = False
    if request.user.is_authenticated:
        pode_gerenciar = (
            request.user.tipo_usuario == 'R' and pet.responsavel_id == request.user.pk
        ) or request.user.is_staff

    context = {
        'pet': pet,
        'registros': r_medicos,
        'pode_gerenciar': pode_gerenciar,
    }

    return render(request, 'pets/detalhe_pet.html', context)


@login_required(login_url='login')
def cadastrar_pet(request):
    if not (request.user.tipo_usuario == 'R' or request.user.is_staff):
        raise PermissionDenied('Somente responsáveis ou administradores podem cadastrar pets.')

    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES)
        formset = RegistroMedicoFormSet(request.POST, prefix='registros')
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                pet = form.save(commit=False)
                pet.responsavel = request.user
                pet.save()
                formset.instance = pet
                formset.save()
            messages.success(request, 'Pet cadastrado com sucesso!')
            return redirect('detalhe_pet', pk=pet.pk)
        else:
            messages.error(request, 'ERRO! Não foi possível cadastrar o pet. Confira os campos abaixo.')
    else:
        form = PetForm()
        formset = RegistroMedicoFormSet(prefix='registros')

    return render(request, 'pets/cadastrar_pet.html', {
        'form': form,
        'formset': formset,
    })


def _pet_do_responsavel(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    pode_alterar = request.user.is_staff or (
        request.user.tipo_usuario == 'R' and pet.responsavel_id == request.user.pk
    )

    if not pode_alterar:
        raise PermissionDenied('Somente o responsável por este pet pode alterá-lo.')
    return pet


@login_required(login_url='login')
@require_http_methods(['GET', 'POST'])
def editar_pet(request, pk):
    pet = _pet_do_responsavel(request, pk)
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES, instance=pet)
        formset = RegistroMedicoFormSet(request.POST, instance=pet, prefix='registros')
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()
            messages.success(request, 'Pet e registros médicos atualizados com sucesso!')
            return redirect('detalhe_pet', pk=pet.pk)
        messages.error(request, 'Não foi possível atualizar o pet. Confira os campos abaixo.')
    else:
        form = PetForm(instance=pet)
        formset = RegistroMedicoFormSet(instance=pet, prefix='registros')

    return render(request, 'pets/editar_pet.html', {
        'form': form,
        'formset': formset,
        'pet': pet,
    })


@login_required(login_url='login')
@require_http_methods(['GET', 'POST'])
def remover_pet(request, pk):
    pet = _pet_do_responsavel(request, pk)
    processo_andamento = pet.status == 'A'

    if request.method == 'POST':
        if processo_andamento:
            messages.error(
                request,
                'Este pet possui um processo de adoção em andamento e não pode ser removido no momento.',
            )
            return redirect('detalhe_pet', pk=pet.pk)
        try:
            pet.delete()
            messages.success(request, 'Pet removido com sucesso!')
            return redirect('lista_pets')
        except ProtectedError:
            messages.error(request, 'Este pet possui registros associados e não pode ser removido.')
            return redirect('detalhe_pet', pk=pet.pk)

    return render(request, 'pets/remover_pet.html', {
        'pet': pet,
        'possui_solicitacoes': processo_andamento,
    })