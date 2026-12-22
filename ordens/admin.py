from django.contrib import admin

from .models import Cliente, Ordem, OrdemServico, Servico, Veiculo


class OrdemServicoInline(admin.TabularInline):
    model = OrdemServico
    extra = 1


class VeiculoInline(admin.TabularInline):
    model = Veiculo
    extra = 0


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ["id", "nome", "cpf", "telefone", "email"]
    list_filter = ["nome"]
    search_fields = ["nome", "cpf", "email"]
    inlines = [VeiculoInline]


@admin.register(Veiculo)
class VeiculoAdmin(admin.ModelAdmin):
    list_display = ["id", "placa", "marca", "modelo", "ano", "cor", "cliente"]
    list_filter = ["marca", "ano"]
    search_fields = ["placa", "marca", "modelo", "cliente__nome"]


@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ["id", "nome", "valor_padrao", "ativo"]
    list_filter = ["ativo"]
    search_fields = ["nome", "descricao"]


@admin.register(Ordem)
class OrdemAdmin(admin.ModelAdmin):
    list_display = ["id", "veiculo", "valor_estimado", "status", "data_abertura"]
    list_filter = ["status", "data_abertura"]
    search_fields = ["veiculo__placa", "veiculo__cliente__nome"]
    inlines = [OrdemServicoInline]