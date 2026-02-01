from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator

class Contribuinte(AbstractUser):
    # Campos de identificação
    cpf_cnpj = models.CharField("CPF/CNPJ", max_length=14, unique=True)
    
    # Campos de contato
    email = models.EmailField("E-mail", unique=True)
    telefone = models.CharField(max_length=20, blank=True)
    
    # Campos de endereço
    endereco = models.CharField("Endereço", max_length=255, blank=True)
    numero = models.CharField("Número", max_length=20, blank=True)
    bairro = models.CharField("Bairro", max_length=100, blank=True)
    cidade = models.CharField("Cidade", max_length=100, blank=True)
    estado = models.CharField("Estado", max_length=2, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'cpf_cnpj'] # Username ainda é required pelo AbstractUser mas será auto-gerado ou ignorado no form

    class Meta:
        verbose_name = "Contribuinte"
        verbose_name_plural = "Contribuintes"

    def __str__(self):
        return self.get_full_name() or self.email

class Sorteio(models.Model):
    titulo = models.CharField(max_length=100)
    data_sorteio = models.DateField()
    ativo = models.BooleanField(default=True)
    periodo_inicio = models.DateField(help_text="Início do período de validade das notas")
    periodo_fim = models.DateField(help_text="Fim do período de validade das notas")
    
    # Dados do Sorteio da Loteria Federal
    numero_concurso = models.IntegerField(null=True, blank=True, help_text="Número do concurso da Loteria Federal")
    premio_1 = models.CharField(max_length=5, null=True, blank=True)
    premio_2 = models.CharField(max_length=5, null=True, blank=True)
    premio_3 = models.CharField(max_length=5, null=True, blank=True)
    premio_4 = models.CharField(max_length=5, null=True, blank=True)
    premio_5 = models.CharField(max_length=5, null=True, blank=True)
    
    # Resultados Calculados (Números sorteados)
    resultado_1 = models.IntegerField(null=True, blank=True)
    resultado_2 = models.IntegerField(null=True, blank=True)
    resultado_3 = models.IntegerField(null=True, blank=True)
    resultado_4 = models.IntegerField(null=True, blank=True)
    resultado_5 = models.IntegerField(null=True, blank=True)
    
    data_apuracao = models.DateTimeField(null=True, blank=True)
    realizado = models.BooleanField(default=False)

    def __str__(self):
        return self.titulo

class NotaFiscal(models.Model):
    participante = models.ForeignKey(Contribuinte, on_delete=models.CASCADE, related_name='notas')
    chave_acesso = models.CharField(max_length=44, unique=True)
    valor = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    data_emissao = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.chave_acesso

class Bilhete(models.Model):
    nota_fiscal = models.ForeignKey(NotaFiscal, on_delete=models.CASCADE, related_name='bilhetes')
    sorteio = models.ForeignKey(Sorteio, on_delete=models.CASCADE, related_name='bilhetes')
    numero_da_sorte = models.PositiveIntegerField()
    is_winner = models.BooleanField(default=False)
    winning_rank = models.PositiveIntegerField(null=True, blank=True, help_text="1 para 1º prêmio, 2 para 2º, etc.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['sorteio', 'numero_da_sorte'], name='unique_ticket_per_draw')
        ]

    def __str__(self):
        return f"{self.sorteio} - {self.numero_da_sorte}"
