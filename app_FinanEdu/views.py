import json
from pathlib import Path
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import Quiz, Resultado, Perfil, Alternativa
from app_FinanEdu.forms import PerfilForm, NomeForm

BASE_DIR = Path(__file__).resolve().parent.parent
QUIZ_JSON = BASE_DIR / "app_FinanEdu" / "static" / "quizzes.json"

def load_static_quizzes():
    """Carrega quizzes de quizzes.json se existir. Retorna lista de dicts."""
    if QUIZ_JSON.exists():
        try:
            with open(QUIZ_JSON, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def quiz_list(request):
    # Primeiro tenta carregar quizzes estáticos (arquivo JSON)
    static_quizzes = load_static_quizzes()
    if static_quizzes:
        contexto = {"static_quizzes": static_quizzes, "from_db": False}
    else:
        quizzes = Quiz.objects.all().order_by("-data_criacao")
        contexto = {"quizzes": quizzes, "from_db": True}
    return render(request, "FinanEdu_game/quiz_list.html", contexto)


def index(request):
    return render(request, "FinanEdu_content/index.html")

def conteudo_introducao(request):
    return render(request, "FinanEdu_content/introducao.html")

def conteudo_orcamento(request):
    return render(request, "FinanEdu_content/orcamento.html")

def conteudo_dividas(request):
    return render(request, "FinanEdu_content/dividas.html")

def conteudo_planejamento(request):
    return render(request, "FinanEdu_content/planejamento.html")

def conteudo_consumo(request):
    return render(request, "FinanEdu_content/consumo.html")


@login_required
def quiz_detail(request, quiz_id):
    """
    Suporta:
    - quizzes vindos do DB (modelo Quiz)
    - quizzes estáticos: neste caso usamos o quiz_id como índice no arquivo JSON (1-based)
    """
    static_quizzes = load_static_quizzes()
    quiz = None
    questoes = []
    is_static = False

    # Checar se existe quizzes estáticos e se quiz_id refere a um deles
    if static_quizzes:
        # nos templates chamamos a url com quiz_id = index (1-based)
        idx = quiz_id - 1
        if 0 <= idx < len(static_quizzes):
            quiz = static_quizzes[idx]
            is_static = True
            questoes = quiz.get("questoes", [])
    if not is_static:
        quiz_obj = get_object_or_404(Quiz, id=quiz_id)
        quiz = quiz_obj
        questoes = quiz_obj.questoes.all().order_by("ordem")

    perfil = Perfil.objects.get(user=request.user)

    if request.method == "POST":
        pontuacao = 0
        total = len(questoes)
        respostas_usuario = {}

        # Se for static, as alternativas terão ids (0..n-1) ou keys fornecidas no JSON
        for i, questao in enumerate(questoes):
            if is_static:
                # questao é dict com 'id' (opcional) e 'alternativas' lista
                qkey = f"questao_{i}"
            else:
                qkey = f"questao_{questao.id}"

            resposta_id = request.POST.get(qkey)
            if resposta_id is None:
                continue

            if is_static:
                # as alternativas em JSON podem ter 'correta': true/false
                try:
                    resposta_idx = int(resposta_id)
                    alternativa = questao["alternativas"][resposta_idx]
                except Exception:
                    alternativa = None
                if alternativa and alternativa.get("correta", False):
                    pontuacao += 1
                respostas_usuario[i] = int(resposta_id)
            else:
                try:
                    alternativa = questao.alternativas.get(id=resposta_id)
                except Alternativa.DoesNotExist:
                    alternativa = None
                if alternativa and alternativa.correta:
                    pontuacao += 1
                respostas_usuario[questao.id] = int(resposta_id)

        fator = {"facil": 1, "medio": 1.5, "dificil": 2}
        dificuldade = quiz.dificuldade if not is_static else quiz.get("dificuldade", "facil")
        xp_ganho = int(pontuacao * 50 * fator.get(dificuldade, 1))
        pontos_ganhos = pontuacao * 10

        # Salvar resultado somente se for quiz do DB (para manter consistência)
        if not is_static:
            resultado = Resultado.objects.create(
                usuario=perfil,
                quiz=quiz,
                pontuacao=pontuacao,
                xp_ganho=xp_ganho,
            )
        else:
            # criar um objeto Resultado temporário (não salvo) com dados mínimos
            resultado = Resultado(usuario=perfil, quiz=Quiz(titulo=quiz.get("titulo")), pontuacao=pontuacao, xp_ganho=xp_ganho)

        perfil.pontos += pontos_ganhos
        perfil.xp += xp_ganho
        perfil.atualizar_nivel()

        messages.success(request, f"Você acertou {pontuacao}/{total}. Ganhou {xp_ganho} XP e {pontos_ganhos} pontos!")
        # Se foi salvo no DB, redirecionar para página de resultado real
        if hasattr(resultado, "id") and resultado.id:
            return redirect("resultado", resultado_id=resultado.id)
        else:
            # passar resultado temporário para renderizar a página de resultado
            return render(request, "FinanEdu_game/resultado.html", {"resultado": resultado, "quiz": quiz, "perfil": perfil, "total": total})

    context = {"quiz": quiz, "questoes": questoes, "is_static": is_static}
    return render(request, "FinanEdu_game/quiz_detail.html", context)

def ranking(request):
    perfis = Perfil.objects.all().order_by("-pontos")
    return render(request, "FinanEdu_game/ranking.html", {"perfis": perfis})

def resultado_view(request, resultado_id):
    resultado = get_object_or_404(Resultado, id=resultado_id)
    if resultado.usuario.user != request.user:
        return HttpResponseForbidden("Você não tem permissão para ver este resultado.")
    perfil = resultado.usuario
    xp_apos = perfil.xp
    xp_ganho = resultado.xp_ganho
    xp_antes = max(0, xp_apos - xp_ganho)
    if perfil.nivel == "Iniciante":
        proximo_nivel_xp = 400
    elif perfil.nivel == "Intermediário":
        proximo_nivel_xp = 1000
    elif perfil.nivel == "Avançado":
        proximo_nivel_xp = 2000
    else:
        proximo_nivel_xp = None

    def pct(valor, limite):
        return int((valor / limite) * 100) if limite and limite > 0 else 100

    pct_antes = pct(xp_antes, proximo_nivel_xp) if proximo_nivel_xp else 100
    pct_depois = pct(xp_apos, proximo_nivel_xp) if proximo_nivel_xp else 100

    contexto = {
        "resultado": resultado,
        "quiz": resultado.quiz,
        "pontuacao": resultado.pontuacao,
        "total": resultado.quiz.questoes.count(),
        "xp_ganho": xp_ganho,
        "perfil": perfil,
        "xp_antes": xp_antes,
        "xp_apos": xp_apos,
        "proximo_nivel_xp": proximo_nivel_xp,
        "pct_antes": pct_antes,
        "pct_depois": pct_depois,
    }
    return render(request, "FinanEdu_game/resultado.html", contexto)

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Bem-vindo(a)!")
            return redirect("index")
        messages.error(request, "Usuário ou senha inválidos")
        return redirect("login")
    return render(request, "FinanEdu_content/login.html")

def logout_view(request):
    logout(request)
    messages.info(request, "Você saiu da conta.")
    return redirect("index")

def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")
        if password1 != password2:
            messages.error(request, "As senhas não conferem.")
            return redirect("cadastro")
        if User.objects.filter(username=username).exists():
            messages.error(request, "Usuário já existe!")
            return redirect("cadastro")
        user = User.objects.create_user(username=username, email=email, password=password1)
        Perfil.objects.create(user=user)
        login(request, user)
        messages.success(request, "Conta criada com sucesso!")
        return redirect("index")
    return render(request, "FinanEdu_content/cadastro.html")

@login_required
def perfil_view(request):
    perfil = Perfil.objects.get(user=request.user)
    resultados = perfil.resultados.select_related("quiz").order_by("-data_realizacao")[:10]

    # Definir o XP necessário para o próximo nível
    if perfil.nivel == "Iniciante":
        proximo_nivel_xp = 400
    elif perfil.nivel == "Intermediário":
        proximo_nivel_xp = 1000
    elif perfil.nivel == "Avançado":
        proximo_nivel_xp = 2000
    else:
        proximo_nivel_xp = None

    # Cálculo seguro da porcentagem
    pct_depois = (
        int((perfil.xp / proximo_nivel_xp) * 100)
        if proximo_nivel_xp else 100
    )

    contexto = {
        "perfil": perfil,
        "resultados": resultados,
        "proximo_nivel_xp": proximo_nivel_xp,
        "pct_depois": pct_depois,
    }

    return render(request, "FinanEdu_content/perfil.html", contexto)


@login_required
def dashboard_view(request):
    perfil = Perfil.objects.get(user=request.user)
    resultados = perfil.resultados.all().order_by('-data_realizacao')  # QuerySet
    # Calcular percentuais para perfil (usado em perfil.html)
    if perfil.nivel == "Iniciante":
        proximo_nivel_xp = 400
    elif perfil.nivel == "Intermediário":
        proximo_nivel_xp = 1000
    elif perfil.nivel == "Avançado":
        proximo_nivel_xp = 2000
    else:
        proximo_nivel_xp = None

    pct_depois = int((perfil.xp / proximo_nivel_xp) * 100) if proximo_nivel_xp else 100

    context = {
        "perfil": perfil,
        "resultados": resultados,
        "proximo_nivel_xp": proximo_nivel_xp,
        "pct_depois": pct_depois,
    }
    return render(request, "FinanEdu_content/dashboard.html", context)

@login_required
def editar_perfil(request):
    perfil = Perfil.objects.get(user=request.user)

    if request.method == "POST":
        form = PerfilForm(request.POST, request.FILES, instance=perfil)
        if form.is_valid():
            form.save()
            messages.success(request, "Foto atualizada com sucesso!")
            return redirect("perfil")
    else:
        form = PerfilForm(instance=perfil)

    return render(request, "FinanEdu_content/editar_perfil.html", {"form": form})

@login_required
def editar_nome(request):
    user = request.user
    if request.method == "POST":
        form = NomeForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Nome Atualizado com Sucesso")
            return redirect("perfil")
    else:
        form = NomeForm(instance=user)
        
    return render(request, "FinanEdu_content/editar_nome.html", {"form": form})