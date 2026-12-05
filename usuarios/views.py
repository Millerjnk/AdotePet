from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from pets.models import Pet
from .models import Usuario, Endereco
from .forms import UsuarioForm, UsuarioCadastroForm, EnderecoForm

def cadastrar_usuario(request):
    if request.user.is_authenticated:
        return redirect('lista_pets')

    if request.method == 'POST':
        user_form = UsuarioCadastroForm(request.POST)
        endereco_form = EnderecoForm(request.POST)

        if user_form.is_valid() and endereco_form.is_valid():
            with transaction.atomic():
                usuario = user_form.save()
                endereco = endereco_form.save(commit= False)
                endereco.usuario = usuario
                endereco.save()

            login(request, usuario)
            messages.success(request, f'Bem-vindo(a) ao AdotePet, {usuario.first_name or usuario.username}!')
            return redirect('lista_pets')
        else:
            messages.error(request, 'Por favor, verifique os campos destacados abaixo.')
    else:
        user_form = UsuarioCadastroForm()
        endereco_form = EnderecoForm()

    return render(request, 'usuarios/cadastrar_usuario.html', {'user_form': user_form, "endereco_form": endereco_form})

def telaLogin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            if user.tipo_usuario == 'A':
                return redirect('lista_pets')

            elif user.tipo_usuario == 'R':
                return redirect('lista_pets')

            else:
                return render(request, 'registration/login.html', {
                    'erro': 'Tipo de usuário inválido.'
                })

        return render(request, 'registration/login.html', {
            'erro': 'Usuário ou senha incorretos.'
        })

    return render(request, 'registration/login.html')

@login_required
def perfil(request):
    usuario = request.user

    try:
        endereco = usuario.endereco
    except Endereco.DoesNotExist:
        endereco = None

    meus_pets = Pet.objects.none()

    if usuario.tipo_usuario == 'R' or usuario.is_staff:
        meus_pets = Pet.objects.filter(responsavel=usuario).select_related('raca', 'raca__especie')


    return render(request, 'usuarios/perfil.html', {
        'usuario': usuario,
        'endereco': endereco,
        'meus_pets': meus_pets,
    })

@login_required
def editar_perfil(request):
    usuario = request.user

    if request.method == 'POST':
        form = UsuarioForm(
            request.POST,
            instance=usuario
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Perfil atualizado com sucesso!'
            )

            return redirect('perfil')

    else:
        form = UsuarioForm(instance=usuario)

    return render(request, 'usuarios/editar_perfil.html', {
        'form': form,
    })