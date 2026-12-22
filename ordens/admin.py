from django.contrib import admin

from .models import Cliente, Ordem, OrdemServico, Servico, Veiculo


class VeiculoInline(admin.TabularInline):
    model = Veiculo
    extra = 0


class OrdemServicoInline(admin.TabularInline):
    model = OrdemServico
    extra = 1


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nome', 'cpf', 'telefone', 'email')
    search_fields = ('nome', 'cpf', 'email')
    inlines = [VeiculoInline]


@admin.register(Veiculo)
class VeiculoAdmin(admin.ModelAdmin):
    list_display = ["id", "placa", "marca_nome", "modelo", "ano", "cor_nome", "cliente"]
    list_filter = ["marca", "cor", "ano"]
    search_fields = ["placa", "marca_outra", "modelo", "cliente__nome"]

@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nome', 'valor_padrao', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('nome', 'descricao')


@admin.register(Ordem)
class OrdemAdmin(admin.ModelAdmin):
    list_display = ('id', 'veiculo', 'status', 'valor_estimado', 'data_abertura')
    list_filter = ('status', 'data_abertura')
    search_fields = ('descricao_problema', 'veiculo__placa', 'veiculo__cliente__nome')
    inlines = [OrdemServicoInline]