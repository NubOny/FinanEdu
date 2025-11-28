from django.db import models
from django.contrib.auth.models import User

class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    pontos = models.IntegerField(default=0)
    xp = models.IntegerField(default=0)
    nivel = models.CharField(max_length=50, default="Iniciante")
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

    def atualizar_nivel(self):
        if self.xp >= 2000:
            self.nivel = "Especialista"
        elif self.xp >= 1000:
            self.nivel = "Avançado"
        elif self.xp >= 400:
            self.nivel = "Intermediário"
        else:
            self.nivel = "Iniciante"
        self.save()

class Quiz(models.Model):
    class Dificuldade(models.TextChoices):
        FACIL = "facil", "Fácil"
        MEDIO = "medio", "Médio"
        DIFICIL = "dificil", "Difícil"

    titulo = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)
    dificuldade = models.CharField(max_length=10, choices= Dificuldade.choices, default= Dificuldade.FACIL)
    data_criacao = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo

class Questao(models.Model):
    quiz = models.ForeignKey(Quiz, related_name="questoes", on_delete=models.CASCADE)
    texto = models.TextField()
    ordem = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.quiz.titulo} - Q{self.ordem}"

class Alternativa(models.Model):
    questao = models.ForeignKey(Questao, related_name="alternativas", on_delete=models.CASCADE)
    texto = models.CharField(max_length=400)
    correta = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.questao} - {self.texto[:40]}"

class Resultado(models.Model):
    usuario = models.ForeignKey(Perfil, on_delete=models.CASCADE, related_name="resultados")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    pontuacao = models.IntegerField()
    xp_ganho = models.IntegerField(default=0)
    data_realizacao = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario.user.username} - {self.quiz.titulo} ({self.pontuacao})"
