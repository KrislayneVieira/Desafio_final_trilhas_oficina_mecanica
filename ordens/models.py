from django.db import models


class Cliente(models.Model):
    nome = models.CharField(max_length=120)
    cpf = models.CharField(max_length=11, unique=True)
    telefone = models.CharField(max_length=15)
    email = models.EmailField()

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} (CPF {self.cpf})"


class Veiculo(models.Model):
    placa = models.CharField(max_length=8, unique=True)
    marca = models.CharField(max_length=40)
    modelo = models.CharField(max_length=60)
    ano = models.PositiveIntegerField()
    cor = models.CharField(max_length=30)
    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, related_name="veiculos"
    )

    class Meta:
        ordering = ["placa"]

    def __str__(self):
        return f"{self.placa} - {self.marca} {self.modelo}"


class Servico(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    descricao = models.TextField()
    valor_padrao = models.DecimalField(max_digits=8, decimal_places=2)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} (R$ {self.valor_padrao})"


class Ordem(models.Model):
    class Status(models.TextChoices):
        ABERTA = "aberta", "Aberta"
        EM_ANDAMENTO = "em_andamento", "Em andamento"
        CONCLUIDA = "concluida", "Concluída"
        CANCELADA = "cancelada", "Cancelada"

    veiculo = models.ForeignKey(
        Veiculo, on_delete=models.PROTECT, related_name="ordens"
    )
    servicos = models.ManyToManyField(
        Servico, through="OrdemServico", related_name="ordens", blank=True
    )
    descricao_problema = models.TextField()
    valor_estimado = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.ABERTA
    )
    data_abertura = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_abertura"]

    def __str__(self):
        return f"OS {self.pk} - {self.veiculo.placa} ({self.get_status_display()})"


class OrdemServico(models.Model):
    """Tabela intermediaria do N:N entre Ordem e Servico.
    Guarda o valor cobrado, que pode ser diferente do valor padrao."""

    ordem = models.ForeignKey(
        Ordem, on_delete=models.CASCADE, related_name="itens"
    )
    servico = models.ForeignKey(
        Servico, on_delete=models.PROTECT, related_name="itens"
    )
    valor_cobrado = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["ordem", "servico"], name="unica_ordem_servico"
            )
        ]

    def __str__(self):
        return f"OS {self.ordem_id} - {self.servico.nome}: R$ {self.valor_cobrado}"