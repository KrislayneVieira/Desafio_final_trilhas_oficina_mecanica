from rest_framework import serializers

from .models import Ordem


class OrdemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ordem
        fields = [
            "id",
            "cliente_nome",
            "placa",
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
                "A descricao do problema deve ter pelo menos 10 caracteres."
            )
        return descricao