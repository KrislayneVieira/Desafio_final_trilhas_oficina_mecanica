from django.db.models import Count, Sum
from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from .models import Cliente, Ordem, OrdemServico, Servico, Veiculo
from .serializers import (
    ClienteSerializer,
    OrdemSerializer,
    ServicoSerializer,
    VeiculoSerializer,
)


def ler_id(request, nome):
    """Le um parametro de id da URL (?cliente=1). Se nao for numero, devolve 400."""
    valor = request.query_params.get(nome)
    if valor is None or valor == "":
        return None
    if not valor.isdigit():
        raise ValidationError({nome: "Informe um id numérico."})
    return int(valor)


class ProtegidoMixin:
    """Apagar um registro que esta em uso (on_delete=PROTECT) gera
    ProtectedError. Aqui ele vira 409 com mensagem clara, e nao 500."""

    mensagem_em_uso = "Não é possível apagar: o registro está em uso."

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"erro": self.mensagem_em_uso}, status=status.HTTP_409_CONFLICT
            )


class ClienteViewSet(ProtegidoMixin, viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["nome", "cpf", "email"]
    ordering_fields = ["nome"]
    mensagem_em_uso = (
        "Não é possível apagar o cliente: ele possui veículos cadastrados."
    )


class VeiculoViewSet(ProtegidoMixin, viewsets.ModelViewSet):
    queryset = Veiculo.objects.select_related("cliente")
    serializer_class = VeiculoSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["placa", "marca", "modelo"]
    ordering_fields = ["placa", "ano"]
    mensagem_em_uso = (
        "Não é possível apagar o veículo: ele possui ordens de serviço."
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        cliente = ler_id(self.request, "cliente")
        if cliente is not None:
            queryset = queryset.filter(cliente_id=cliente)
        marca = self.request.query_params.get("marca")
        if marca:
            queryset = queryset.filter(marca=marca)
        return queryset

class ServicoViewSet(ProtegidoMixin, viewsets.ModelViewSet):
    queryset = Servico.objects.all()
    serializer_class = ServicoSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["nome", "descricao"]
    ordering_fields = ["nome", "valor_padrao"]
    mensagem_em_uso = (
        "Não é possível apagar o serviço: ele já foi usado em ordens de serviço."
    )


class OrdemViewSet(viewsets.ModelViewSet):
    """Ordens de serviço da oficina."""

    queryset = Ordem.objects.select_related("veiculo__cliente").prefetch_related(
        "servicos"
    )
    serializer_class = OrdemSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["veiculo__placa", "veiculo__cliente__nome", "descricao_problema"]
    ordering_fields = ["data_abertura", "valor_estimado"]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_param = self.request.query_params.get("status")
        placa = self.request.query_params.get("placa")
        if status_param:
            queryset = queryset.filter(status=status_param)
        if placa:
            queryset = queryset.filter(veiculo__placa__iexact=placa)
        # Filtros pelos relacionamentos
        veiculo = ler_id(self.request, "veiculo")
        cliente = ler_id(self.request, "cliente")
        servico = ler_id(self.request, "servico")
        if veiculo is not None:
            queryset = queryset.filter(veiculo_id=veiculo)
        if cliente is not None:
            queryset = queryset.filter(veiculo__cliente_id=cliente)
        if servico is not None:
            queryset = queryset.filter(servicos__id=servico)
        return queryset

    @action(detail=True, methods=["post"])
    def concluir(self, request, pk=None):
        ordem = self.get_object()  # gera 404 se o id nao existir
        if ordem.status == Ordem.Status.CANCELADA:
            return Response(
                {"erro": "Ordem cancelada não pode ser concluída."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        ordem.status = Ordem.Status.CONCLUIDA
        ordem.save()
        return Response(self.get_serializer(ordem).data)


@api_view(["GET"])
def resumo(request):
    """Resumo das ordens por status e serviços mais usados."""
    por_status = {s: 0 for s in Ordem.Status.values}
    for linha in Ordem.objects.values("status").annotate(total=Count("id")):
        por_status[linha["status"]] = linha["total"]
    soma = Ordem.objects.aggregate(total=Sum("valor_estimado"))["total"] or 0
    # Consulta agregada (extra): servicos mais usados nas ordens
    mais_usados = (
        OrdemServico.objects.values("servico__nome")
        .annotate(total=Count("id"))
        .order_by("-total", "servico__nome")[:5]
    )
    return Response(
        {
            "total_ordens": Ordem.objects.count(),
            "por_status": por_status,
            "valor_estimado_total": soma,
            "servicos_mais_usados": [
                {"servico": linha["servico__nome"], "total": linha["total"]}
                for linha in mais_usados
            ],
        }
    )

def _opcoes(choices):
    return [{"valor": valor, "nome": nome} for valor, nome in choices]


@api_view(["GET"])
def opcoes(request):
    """Listas de opções para montar os campos de seleção (marca, cor, status)."""
    return Response(
        {
            "marcas": _opcoes(Veiculo.Marca.choices),
            "cores": _opcoes(Veiculo.Cor.choices),
            "status_ordem": _opcoes(Ordem.Status.choices),
            "observacao": "Escolhendo 'outra' em marca ou cor, informe o nome em marca_outra ou cor_outra.",
        }
    )