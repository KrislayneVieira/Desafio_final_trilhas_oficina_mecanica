from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import OrdemViewSet, resumo

router = DefaultRouter()
router.register("ordens", OrdemViewSet, basename="ordem")

urlpatterns = [
    # IMPORTANTE: "resumo/" vem ANTES do router. Senao o router interpreta
    # "resumo" como um <id> em /api/ordens/<id>/ e devolve 404.
    path("ordens/resumo/", resumo, name="ordens-resumo"),
    path("", include(router.urls)),
]