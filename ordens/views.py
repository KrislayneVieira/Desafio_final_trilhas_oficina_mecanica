from django.db.models import Count, Sum
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from .models import Cliente, Ordem, OrdemServico, Servico, Veiculo
from .serializers import (
    ClienteSerializer,
    OrdemSerializer,
    ServicoSerializer,
    VeiculoSerializer,
)


class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["nome", "cpf", "email"]
    ordering_fields = ["nome"]


class VeiculoViewSet(viewsets.ModelViewSet):
    queryset = Veiculo.objects.select_related("cliente")
    serializer_class = VeiculoSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["placa", "marca", "modelo"]
    ordering_fields = ["placa", "ano"]


class ServicoViewSet(viewsets.ModelViewSet):
    queryset = Servico.objects.all()
    serializer_class = ServicoSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["nome", "descricao"]
    ordering_fields = ["nome", "valor_padrao"]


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