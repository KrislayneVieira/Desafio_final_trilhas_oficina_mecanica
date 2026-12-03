from django.contrib import admin

from .models import Ordem


@admin.register(Ordem)
class OrdemAdmin(admin.ModelAdmin):
    list_display = ["id", "cliente_nome", "placa", "valor_estimado", "status", "data_abertura"]
    list_filter = ["status", "data_abertura"]
    search_fields = ["cliente_nome", "placa"]