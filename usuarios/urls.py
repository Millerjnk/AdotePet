from django.contrib.auth.views import LogoutView
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from . import views

urlpatterns = [
    path('', views.telaLogin, name='login'),
    path('cadastrar/', views.cadastrar_usuario, name='cadastrar_usuario'),
    path('logout/', LogoutView.as_view(next_page='lista_pets'), name='logout'),
    path('perfil/', views.perfil, name='perfil'),
    path('perfil/editar', views.editar_perfil, name='editar_perfil'),
    path('google/login/', views.google_login, name='google_login'),
    path('google/callback/', views.google_callback, name='google_callback'),

    path(
        'recuperar-senha/',
        auth_views.PasswordResetView.as_view(
            template_name='usuarios/recuperar_senha.html',
            email_template_name='usuarios/recuperar_senha_email.html',
            html_email_template_name='usuarios/recuperar_senha_email.html',
            subject_template_name='usuarios/recuperar_senha_assunto.txt',
            success_url=reverse_lazy('password_reset_done'),
        ),
        name='password_reset',
    ),
    path(
        'recuperar-senha/enviado/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='usuarios/recuperar_senha_enviado.html',
        ),
        name='password_reset_done',
    ),
    path(
        'recuperar-senha/confirmar/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='usuarios/recuperar_senha_confirmar.html',
            success_url=reverse_lazy('password_reset_complete'),
        ),
        name='password_reset_confirm',
    ),
    path(
        'recuperar-senha/concluido/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='usuarios/recuperar_senha_concluido.html'
        ),
        name='password_reset_complete',
    ),
]