from django.contrib.auth.views import LogoutView
from django.urls import path
from . import views

urlpatterns = [
        path('', views.telaLogin, name='login'),
        path('cadastrar/', views.cadastrar_usuario, name= 'cadastrar_usuario'),
        path('logout/', LogoutView.as_view(next_page='lista_pets'), name='logout'),
        path('perfil/', views.perfil, name='perfil'),
        path('perfil/editar', views.editar_perfil, name='editar_perfil'),
]
