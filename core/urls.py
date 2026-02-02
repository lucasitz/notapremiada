from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('meus-dados/', views.edit_profile, name='edit_profile'),
    path('cadastro-nota/', views.cadastro_nota, name='cadastro_nota'),
    path('consultar-dados-nota/', views.consultar_dados_nota, name='consultar_dados_nota'),
    path('meus-bilhetes/', views.meus_bilhetes, name='meus_bilhetes'),
    path('upload-pdf/', views.processar_upload_pdf, name='processar_upload_pdf'),
    path('minhas-notas/', views.minhas_notas, name='minhas_notas'),
    path('notas/<int:pk>/', views.detalhe_nota, name='detalhe_nota'),
    path('notas/<int:pk>/delete/', views.delete_nota, name='delete_nota'),
    path('metodologia/', views.metodologia, name='metodologia'),
    path('sorteios/', views.sorteios_list, name='sorteios_list'),
]
