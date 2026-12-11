from datetime import date

from django.db import transaction
from rest_framework import serializers

from .models import Cliente, Ordem, OrdemServico, Servico, Veiculo


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["id", "nome", "cpf", "telefone", "email"]
        read_only_fields = ["id"]

    def validate_cpf(self, cpf):
        if not cpf.isdigit() or len(cpf) != 11:
            raise serializers.ValidationError(
                "O CPF deve ter exatamente 11 dígitos numéricos."
            )
        return cpf


class VeiculoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Veiculo
        fields = ["id", "placa", "marca", "modelo", "ano", "cor", "cliente"]
        read_only_fields = ["id"]

    def validate_placa(self, placa):
        placa = placa.strip().upper()
        if len(placa) < 7:
            raise serializers.ValidationError(
                "A placa deve ter pelo menos 7 caracteres."
            )
        return placa

    def validate_ano(self, ano):
        if ano < 1900 or ano > date.today().year + 1:
            raise serializers.ValidationError("Informe um ano de fabricação válido.")
        return ano


class ServicoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Servico
        fields = ["id", "nome", "descricao", "valor_padrao", "ativo"]
        read_only_fields = ["id"]

    def validate_valor_padrao(self, valor):
        if valor < 0:
            raise serializers.ValidationError(
                "O valor padrão deve ser maior ou igual a zero."
            )
        return valor


class OrdemSerializer(serializers.ModelSerializer):
    # N:N com tabela intermediaria: o DRF nao grava sozinho, entao
    # declaramos o campo e gravamos os itens em create() e update().
    servicos = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Servico.objects.all(), required=False
    )
    # Campos so de leitura, vindos do veiculo (facilitam a visualizacao).
    placa = serializers.CharField(source="veiculo.placa", read_only=True)
    cliente_nome = serializers.CharField(
        source="veiculo.cliente.nome", read_only=True
    )

    class Meta:
        model = Ordem
        fields = [
            "id",
            "veiculo",
            "placa",
            "cliente_nome",
            "servicos",
            "descricao_problema",
            "valor_estimado",
            "status",
            "data_abertura",
        ]
        read_only_fields = ["id", "data_abertura"]

    def validate_valor_estimado(self, valor):
        if valor < 0:
            raise serializers.ValidationError(
                "O valor estimado deve ser maior ou igual a zero."
            )
        return valor

    def validate_descricao_problema(self, descricao):
        if len(descricao.strip()) < 10:
            raise serializers.ValidationError(
                "A descrição do problema deve ter pelo menos 10 caracteres."
            )
        return descricao

    def _gravar_servicos(self, ordem, servicos):
        # Remove os que sairam e cria os novos, copiando o valor padrao.
        OrdemServico.objects.filter(ordem=ordem).exclude(
            servico__in=servicos
        ).delete()
        for servico in servicos:
            OrdemServico.objects.get_or_create(
                ordem=ordem,
                servico=servico,
                defaults={"valor_cobrado": servico.valor_padrao},
            )

    @transaction.atomic
    def create(self, validated_data):
        servicos = validated_data.pop("servicos", [])
        ordem = super().create(validated_data)
        self._gravar_servicos(ordem, servicos)
        return ordem

    @transaction.atomic
    def update(self, instance, validated_data):
        servicos = validated_data.pop("servicos", None)
        ordem = super().update(instance, validated_data)
        if servicos is not None:
            self._gravar_servicos(ordem, servicos)
        return ordem
