from django.db import models
from django.core.validators import MinValueValidator


class Cliente(models.Model):
    nome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=11, unique=True)
    telefone = models.CharField(max_length=20)
    email = models.EmailField(max_length=254)

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return '{} (CPF {})'.format(self.nome, self.cpf)
    

class Veiculo(models.Model):
    class Marca(models.TextChoices):
        FIAT = "fiat", "Fiat"
        VOLKSWAGEN = "volkswagen", "Volkswagen"
        CHEVROLET = "chevrolet", "Chevrolet"
        FORD = "ford", "Ford"
        TOYOTA = "toyota", "Toyota"
        HONDA = "honda", "Honda"
        HYUNDAI = "hyundai", "Hyundai"
        RENAULT = "renault", "Renault"
        JEEP = "jeep", "Jeep"
        NISSAN = "nissan", "Nissan"
        OUTRA = "outra", "Outra"

    class Cor(models.TextChoices):
        BRANCO = "branco", "Branco"
        PRETO = "preto", "Preto"
        PRATA = "prata", "Prata"
        CINZA = "cinza", "Cinza"
        VERMELHO = "vermelho", "Vermelho"
        AZUL = "azul", "Azul"
        VERDE = "verde", "Verde"
        AMARELO = "amarelo", "Amarelo"
        OUTRA = "outra", "Outra"

    placa = models.CharField(max_length=8, unique=True)
    # Lista de opcoes. Se escolher "Outra", escreve o nome em marca_outra.
    marca = models.CharField(max_length=40, choices=Marca.choices)
    marca_outra = models.CharField(max_length=40, blank=True)
    modelo = models.CharField(max_length=60)
    ano = models.PositiveIntegerField()
    cor = models.CharField(max_length=30, choices=Cor.choices)
    cor_outra = models.CharField(max_length=30, blank=True)
    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, related_name="veiculos"
    )

    class Meta:
        ordering = ["placa"]

    @property
    def marca_nome(self):
        """Nome da marca para mostrar: o digitado (se 'Outra') ou o da lista."""
        if self.marca == self.Marca.OUTRA:
            return self.marca_outra
        return self.get_marca_display()

    @property
    def cor_nome(self):
        if self.cor == self.Cor.OUTRA:
            return self.cor_outra
        return self.get_cor_display()

    def __str__(self):
        return f"{self.placa} - {self.marca_nome} {self.modelo}"


class Servico(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    descricao = models.TextField(blank=True)
    valor_padrao = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return '{} - R$ {}'.format(self.nome, self.valor_padrao)





class Ordem(models.Model):
    class Status(models.TextChoices):
        ABERTA = "aberta", "Aberta"
        EM_ANDAMENTO = "em_andamento", "Em andamento"
        CONCLUIDA = "concluida", "Concluída"
        CANCELADA = "cancelada", "Cancelada"

    # cliente_nome = models.CharField(max_length=100)
    # placa = models.CharField(max_length=8)
    # descricao_problema = models.TextField()
    # valor_estimado = models.DecimalField(max_digits=10, decimal_places=2)
    # status = models.CharField(
    #     max_length=20, choices=Status.choices, default=Status.ABERTA
    # )
    # data_abertura = models.DateTimeField(auto_now_add=True)
    
    veiculo = models.ForeignKey(
        Veiculo,
        on_delete=models.PROTECT,
        related_name='ordens',
    )
    servicos = models.ManyToManyField(
        Servico,
        through='OrdemServico',
        related_name='ordens',
    )
    descricao_problema = models.TextField()
    valor_estimado = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    status = models.CharField(max_length=20, choices= Status, default='aberta')
    data_abertura = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return 'Ordem #{} - Veículo: {} - Status: {} - Valor Estimado: {}'.format(
            self.pk, self.veiculo.placa, self.status, self.valor_estimado
        )

    class Meta:
        ordering = ["-data_abertura"]
        
        
class OrdemServico(models.Model):
    ordem = models.ForeignKey(
        Ordem,
        on_delete=models.CASCADE,
        related_name='itens',
    )
    servico = models.ForeignKey(
        Servico,
        on_delete=models.PROTECT,
        related_name='itens',
    )
    valor_cobrado = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['ordem', 'servico'],
                name='unique_servico_por_ordem',
            ),
        ]

    def __str__(self):
        return '{} em {} - R$ {}'.format(self.servico.nome, self.ordem_id, self.valor_cobrado)