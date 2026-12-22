from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ClienteViewSet,
    OrdemViewSet,
    ServicoViewSet,
    VeiculoViewSet,
    opcoes,
    resumo,
)

router = DefaultRouter()
router.register("clientes", ClienteViewSet, basename="cliente")
router.register("veiculos", VeiculoViewSet, basename="veiculo")
router.register("servicos", ServicoViewSet, basename="servico")
router.register("ordens", OrdemViewSet, basename="ordem")

urlpatterns = [
    path("opcoes/", opcoes, name="opcoes"),
    # IMPORTANTE: "resumo/" vem ANTES do router. Senao o router interpreta
    # "resumo" como um <id> em /api/ordens/<id>/ e devolve 404.
    path("ordens/resumo/", resumo, name="ordens-resumo"),
    path("", include(router.urls)),
]