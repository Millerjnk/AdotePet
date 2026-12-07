import json
import secrets
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from pets.models import Pet
from .forms import EnderecoForm, UsuarioCadastroForm, UsuarioForm
from .models import Endereco, Usuario


def _url_segura(request, destino):
    if destino and url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()}):
        return destino
    return None


def cadastrar_usuario(request):
    if request.user.is_authenticated:
        return redirect('lista_pets')

    if request.method == 'POST':
        user_form = UsuarioCadastroForm(request.POST)
        endereco_form = EnderecoForm(request.POST)

        if user_form.is_valid() and endereco_form.is_valid():
            with transaction.atomic():
                usuario = user_form.save()
                endereco = endereco_form.save(commit=False)
                endereco.usuario = usuario
                endereco.save()

            login(request, usuario, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'Bem-vindo(a) ao AdotePet, {usuario.first_name or usuario.username}!')
            return redirect('lista_pets')
        else:
            messages.error(request, 'Por favor, verifique os campos destacados abaixo.')
    else:
        google_prefill = request.session.pop('google_prefill', None)
        user_form = UsuarioCadastroForm(initial=google_prefill)
        endereco_form = EnderecoForm()

    return render(request, 'usuarios/cadastrar_usuario.html', {
        'user_form': user_form,
        'endereco_form': endereco_form,
    })


def telaLogin(request):
    if request.user.is_authenticated:
        return redirect('lista_pets')

    next_url = request.POST.get('next') or request.GET.get('next', '')

    if request.method == 'POST':
        identificador = request.POST.get('username', '').strip()
        password = request.POST.get('password')

        username_real = identificador
        if '@' in identificador:
            usuario_por_email = Usuario.objects.filter(email__iexact=identificador).first()
            if usuario_por_email:
                username_real = usuario_por_email.username

        user = authenticate(request, username=username_real, password=password)

        if user is not None:
            login(request, user)
            destino = _url_segura(request, next_url)
            if destino:
                return redirect(destino)

            if user.tipo_usuario in ['A', 'R'] or user.is_staff:
                return redirect('lista_pets')

            return render(request, 'registration/login.html', {
                'erro': 'Tipo de usuário inválido.',
                'next': next_url,
            })

        return render(request, 'registration/login.html', {
            'erro': 'Usuário/e-mail ou senha incorretos.',
            'next': next_url,
        })

    return render(request, 'registration/login.html', {'next': next_url})


def google_login(request):
    if request.user.is_authenticated:
        return redirect('lista_pets')

    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        messages.error(request, 'Login com Google não configurado no servidor (.env).')
        return redirect('login')

    state = secrets.token_urlsafe(16)
    request.session['google_oauth_state'] = state
    request.session['google_oauth_next'] = request.GET.get('next', '')
    redirect_uri = request.build_absolute_uri(reverse('google_callback'))

    params = urlencode({
        'client_id': settings.GOOGLE_CLIENT_ID,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state,
        'prompt': 'select_account',
    })
    return redirect(f'https://accounts.google.com/o/oauth2/v2/auth?{params}')


def google_callback(request):
    state_recebido = request.GET.get('state')
    state_salvo = request.session.pop('google_oauth_state', None)
    next_url = request.session.pop('google_oauth_next', '')
    code = request.GET.get('code')

    if not code or not state_recebido or state_recebido != state_salvo:
        messages.error(request, 'Não foi possível validar o login com o Google. Tente novamente.')
        return redirect('login')

    redirect_uri = request.build_absolute_uri(reverse('google_callback'))

    token_data = urlencode({
        'code': code,
        'client_id': settings.GOOGLE_CLIENT_ID,
        'client_secret': settings.GOOGLE_CLIENT_SECRET,
        'redirect_uri': redirect_uri,
        'grant_type': 'authorization_code',
    }).encode('utf-8')

    try:
        token_req = Request('https://oauth2.googleapis.com/token', data=token_data, method='POST')
        with urlopen(token_req, timeout=10) as resp:
            tokens = json.loads(resp.read().decode('utf-8'))

        userinfo_req = Request(
            'https://www.googleapis.com/oauth2/v3/userinfo',
            headers={'Authorization': f"Bearer {tokens['access_token']}"},
        )
        with urlopen(userinfo_req, timeout=10) as resp:
            userinfo = json.loads(resp.read().decode('utf-8'))
    except Exception:
        messages.error(request, 'Erro ao comunicar com o Google. Verifique suas credenciais e tente novamente.')
        return redirect('login')

    email = userinfo.get('email', '').strip().lower()
    if not email:
        messages.error(request, 'O Google não retornou um endereço de e-mail válido.')
        return redirect('login')

    usuario = Usuario.objects.filter(email__iexact=email).first()

    if usuario:
        if not usuario.is_active:
            messages.error(request, 'Esta conta está desativada.')
            return redirect('login')

        login(request, usuario, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(request, f'Bem-vindo(a) de volta, {usuario.first_name or usuario.username}!')
        return redirect(_url_segura(request, next_url) or 'lista_pets')

    request.session['google_prefill'] = {
        'email': email,
        'first_name': userinfo.get('given_name', ''),
        'last_name': userinfo.get('family_name', ''),
    }
    messages.info(request, f'Nenhuma conta encontrada para {email}. Complete seu cadastro abaixo para vinculá-lo.')
    return redirect('cadastrar_usuario')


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
        form = UsuarioForm(request.POST, instance=usuario)

        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil atualizado com sucesso!')
            return redirect('perfil')
    else:
        form = UsuarioForm(instance=usuario)

    return render(request, 'usuarios/editar_perfil.html', {
        'form': form,
    })