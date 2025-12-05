from django.urls import path, include
from app_FinanEdu import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.login_view , name='login'),
    path('cadastro/', views.register_view , name='cadastro'),
    path('logout/', views.logout_view , name='logout'),
    path('quizzes/', views.quiz_list , name='quiz_list'),
    path('quizzes/<int:quiz_id>/', views.quiz_detail , name='quiz_detail'),
    path('ranking/', views.ranking , name='ranking'),
    path('perfil/', views.perfil_view , name='perfil'),
    path('resultado/<int:resultado_id>/', views.resultado_view , name='resultado'),
    path('dashboard/', views.dashboard_view , name='dashboard'),
    path('perfil/editar/', views.editar_perfil , name='editar_perfil'),
    path("perfil/editar_nome/", views.editar_nome, name="editar_nome"),
    path('conteudos/introducao/', views.conteudo_introducao , name='conteudo_introducao'),
    path('conteudos/orcamento/', views.conteudo_orcamento , name='conteudo_orcamento'),
    path('conteudos/dividas/', views.conteudo_dividas , name='conteudo_dividas'),
    path('conteudos/planejamento/', views.conteudo_planejamento , name='conteudo_planejamento'),
    path('conteudos/consumo/', views.conteudo_consumo , name='conteudo_consumo'),
]
