from django.db.models import Count, Sum
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from .models import Ordem
from .serializers import OrdemSerializer


class OrdemViewSet(viewsets.ModelViewSet):
    """CRUD completo: list, create, retrieve, update (PUT), partial_update (PATCH), destroy."""

    queryset = Ordem.objects.all()
    serializer_class = OrdemSerializer
    # Extras: ?search=... e ?ordering=...
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["cliente_nome", "placa", "descricao_problema"]
    ordering_fields = ["data_abertura", "valor_estimado"]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_param = self.request.query_params.get("status")
        placa = self.request.query_params.get("placa")
        if status_param:
            queryset = queryset.filter(status=status_param)
        if placa:
            queryset = queryset.filter(placa__iexact=placa)
        return queryset

    @action(detail=True, methods=["post"])
    def concluir(self, request, pk=None):
        ordem = self.get_object()  # gera 404 se o id nao existir
        if ordem.status == Ordem.Status.CANCELADA:
            return Response(
                {"erro": "Ordem cancelada nao pode ser concluida."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        ordem.status = Ordem.Status.CONCLUIDA
        ordem.save()
        return Response(self.get_serializer(ordem).data)


@api_view(["GET"])
def resumo(request):
    """Rota auxiliar escrita com @api_view (estilo funcional)."""
    por_status = {s: 0 for s in Ordem.Status.values}
    for linha in Ordem.objects.values("status").annotate(total=Count("id")):
        por_status[linha["status"]] = linha["total"]
    soma = Ordem.objects.aggregate(total=Sum("valor_estimado"))["total"] or 0
    return Response(
        {
            "total_ordens": Ordem.objects.count(),
            "por_status": por_status,
            "valor_estimado_total": soma,
        }
    )