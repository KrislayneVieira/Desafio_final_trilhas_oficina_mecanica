from django.db import models

class Ordem(models.Model):
    
    STATUS_CHOICES = [
        ('aberta', 'Aberta'),
        ('em_andamento', 'Em andamento'),
        ('concluida', 'Concluída'),
        ('cancelada', 'Cancelada'),
    ]
    
    cliente_nome = models.CharField(max_length=100)
    orcamento_aprovado = models.BooleanField(choices=[(True, 'Sim'), (False, 'Não')])
    descricao_problema = models.TextField()
    valor_estimado = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='aberta')
    data_abertura = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return "Ordem de Serviço - Cliente: {} - Status: {} - Valor Estimado: {}".format(self.cliente_nome, self.status, self.valor_estimado)
    
    class Meta:
        ordering = ['-data_abertura']