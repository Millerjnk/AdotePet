from django.urls import path
from . import views

urlpatterns = [
    path('', views.minhas_adocoes, name='minhas_adocoes'),
    path('solicitar/<int:pet_pk>/', views.solicitar_adocao, name = 'solicitar_adocao'),
    path('status/<int:aplicacao_pk>/<str:novo_status>/', views.atualizar_status_aplicacao, name= 'atualizar_status_aplicacao'),
    path('visitas/', views.lista_visitas, name='lista_visitas'),
    path('visitas/agendar/<int:aplicacao_pk>/', views.agendar_visita, name= 'agendar_visita'),
    path('termo/<int:aplicacao_pk>/', views.ver_termo_adocao, name= 'ver_termo_adocao'),   
    path('excluir/<int:aplicacao_pk>/', views.excluir_aplicacao, name='excluir_aplicacao'), 
]