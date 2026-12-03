from django.db import models


class Ordem(models.Model):
    class Status(models.TextChoices):
        ABERTA = "aberta", "Aberta"
        EM_ANDAMENTO = "em_andamento", "Em andamento"
        CONCLUIDA = "concluida", "Concluída"
        CANCELADA = "cancelada", "Cancelada"

    cliente_nome = models.CharField(max_length=100)
    placa = models.CharField(max_length=8)
    descricao_problema = models.TextField()
    valor_estimado = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.ABERTA
    )
    data_abertura = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return "Ordem de Serviço - Cliente: {} - Placa: {} - Status: {}".format(
            self.cliente_nome, self.placa, self.status
        )

    class Meta:
        ordering = ["-data_abertura"]