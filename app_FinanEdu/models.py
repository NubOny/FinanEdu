from django.db import models

class Usuario(models.Model):
    class Sexo(models.TextChoices):
        MASCULINO = 'M', 'Masculino'
        FEMININO = 'F', 'Feminino'
        OUTRO = 'O', 'Outro'

    nome = models.CharField(max_length=100, null=False, blank=False)
    idade = models.IntegerField(null=False, blank=False)
    sexo = models.CharField(max_length=1, choices=Sexo.choices, blank=False, null=False)
    telefone = models.CharField(max_length=15, null=True, blank=True)
    pontos = models.IntegerField(null=True, blank=False, default=0)
    