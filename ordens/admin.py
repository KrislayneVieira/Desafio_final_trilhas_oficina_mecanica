from django.contrib import admin
from .models import Ordem


@admin.register(Ordem)
class OrdemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente_nome', 'status', 'valor_estimado', 'orcamento_aprovado', 'data_abertura')
    list_filter = ('status', 'orcamento_aprovado', 'data_abertura')
    search_fields = ('cliente_nome', 'descricao_problema')