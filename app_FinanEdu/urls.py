from django.contrib import admin
from django.urls import path, include
from app_FinanEdu import views

urlpatterns = [
    # path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('login/', views.login_views , name='login'),
    path('cadastro/', views.cadastro_views , name='cadastro'),
    path('logout/', views.logout_views , name='logout'),
    path('quizzes/', views.quiz_list , name='quiz_list'),
    path('quizzes/<int:quiz_id>/', views.quiz_detail , name='quiz_detail'),
    path('ranking/', views.ranking , name='ranking'),
    path('perfil/', views.perfil_view , name='perfil'),
    path('resultado/<int:resultado_id>/', views.resultado_view , name='resultado'),
    path('dashboard/', views.dashboard_view , name='dashboard'),
    path('perfil/editar/', views.editar_perfil , name='editar_perfil'),
    path('conteudos/introducao/', views.introducao , name='conteudo_introducao'),
    path('conteudos/orcamento/', views.orcamento , name='conteudo_orcamento'),
    path('conteudos/dividas/', views.dividas , name='conteudo_dividas'),
    path('conteudos/planejamento/', views.conteudo_planejamento , name='conteudo_planejamento'),
    path('conteudos/consumo/', views.consumo , name='conteudo_consumo'),
]
