from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Cliente, Ordem, OrdemServico, Servico, Veiculo


class BaseTest(APITestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(
            nome="Joao Silva", cpf="12345678901",
            telefone="98999990000", email="joao@email.com",
        )
        self.veiculo = Veiculo.objects.create(
            placa="ABC1D23", marca="fiat", modelo="Uno",
            ano=2015, cor="prata", cliente=self.cliente,
        )
        self.servico = Servico.objects.create(
            nome="Troca de oleo", descricao="Oleo e filtro",
            valor_padrao=Decimal("150.00"),
        )
        self.ordem = Ordem.objects.create(
            veiculo=self.veiculo,
            descricao_problema="Barulho estranho no motor",
            valor_estimado=Decimal("350.00"),
        )

    def dados_ordem(self, **extra):
        dados = {
            "veiculo": self.veiculo.pk,
            "descricao_problema": "Barulho estranho no motor",
            "valor_estimado": "350.00",
        }
        dados.update(extra)
        return dados


class OrdemAPITest(BaseTest):
    def test_listar_200(self):
        r = self.client.get("/api/ordens/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["results"][0]["placa"], "ABC1D23")
        self.assertEqual(r.data["results"][0]["cliente_nome"], "Joao Silva")

    def test_criar_201(self):
        r = self.client.post("/api/ordens/", self.dados_ordem(), format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.data["veiculo"], self.veiculo.pk)

    def test_criar_com_servicos_copia_valor_padrao(self):
        r = self.client.post(
            "/api/ordens/",
            self.dados_ordem(servicos=[self.servico.pk]),
            format="json",
        )
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["servicos"], [self.servico.pk])
        item = OrdemServico.objects.get(ordem_id=r.data["id"])
        self.assertEqual(item.valor_cobrado, Decimal("150.00"))

    def test_criar_veiculo_inexistente_400(self):
        r = self.client.post("/api/ordens/", self.dados_ordem(veiculo=9999), format="json")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("veiculo", r.data)

    def test_criar_servico_inexistente_400(self):
        r = self.client.post("/api/ordens/", self.dados_ordem(servicos=[9999]), format="json")
        self.assertEqual(r.status_code, 400)

    def test_criar_valor_negativo_400(self):
        r = self.client.post("/api/ordens/", self.dados_ordem(valor_estimado="-1"), format="json")
        self.assertEqual(r.status_code, 400)

    def test_criar_descricao_curta_400(self):
        r = self.client.post("/api/ordens/", self.dados_ordem(descricao_problema="curta"), format="json")
        self.assertEqual(r.status_code, 400)

    def test_detalhar_404(self):
        self.assertEqual(self.client.get("/api/ordens/9999/").status_code, 404)

    def test_put_200(self):
        r = self.client.put(
            f"/api/ordens/{self.ordem.pk}/",
            self.dados_ordem(valor_estimado="480.00", status="em_andamento"),
            format="json",
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["status"], "em_andamento")

    def test_patch_servicos_troca_e_remove(self):
        outro = Servico.objects.create(
            nome="Alinhamento", descricao="Alinhar rodas", valor_padrao=Decimal("90.00")
        )
        url = f"/api/ordens/{self.ordem.pk}/"
        self.client.patch(url, {"servicos": [self.servico.pk]}, format="json")
        r = self.client.patch(url, {"servicos": [outro.pk]}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["servicos"], [outro.pk])

    def test_patch_sem_servicos_mantem_itens(self):
        url = f"/api/ordens/{self.ordem.pk}/"
        self.client.patch(url, {"servicos": [self.servico.pk]}, format="json")
        r = self.client.patch(url, {"valor_estimado": "999.00"}, format="json")
        self.assertEqual(r.data["servicos"], [self.servico.pk])

    def test_delete_204(self):
        r = self.client.delete(f"/api/ordens/{self.ordem.pk}/")
        self.assertEqual(r.status_code, 204)

    def test_verbo_nao_permitido_405(self):
        self.assertEqual(self.client.put("/api/ordens/").status_code, 405)

    def test_concluir_ok(self):
        r = self.client.post(f"/api/ordens/{self.ordem.pk}/concluir/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["status"], "concluida")

    def test_concluir_cancelada_400(self):
        self.ordem.status = "cancelada"
        self.ordem.save()
        r = self.client.post(f"/api/ordens/{self.ordem.pk}/concluir/")
        self.assertEqual(r.status_code, 400)

    def test_concluir_inexistente_404(self):
        self.assertEqual(self.client.post("/api/ordens/9999/concluir/").status_code, 404)


class FiltrosTest(BaseTest):
    def setUp(self):
        super().setUp()
        outro_cliente = Cliente.objects.create(
            nome="Maria Souza", cpf="98765432100",
            telefone="98988880000", email="maria@email.com",
        )
        outro_veiculo = Veiculo.objects.create(
            placa="XYZ9K88", marca="volkswagem", modelo="Gol",
            ano=2012, cor="preto", cliente=outro_cliente,
        )
        self.outra = Ordem.objects.create(
            veiculo=outro_veiculo, descricao_problema="Freio com ruido ao frear",
            valor_estimado=Decimal("200.00"), status="concluida",
        )
        self.outro_cliente = outro_cliente
        self.outro_veiculo = outro_veiculo
        OrdemServico.objects.create(
            ordem=self.outra, servico=self.servico, valor_cobrado=Decimal("150.00")
        )

    def contar(self, query):
        return self.client.get(f"/api/ordens/?{query}").data["count"]

    def test_filtro_status(self):
        self.assertEqual(self.contar("status=concluida"), 1)

    def test_filtro_placa_ignora_maiuscula(self):
        self.assertEqual(self.contar("placa=abc1d23"), 1)

    def test_filtro_veiculo(self):
        self.assertEqual(self.contar(f"veiculo={self.outro_veiculo.pk}"), 1)

    def test_filtro_cliente(self):
        self.assertEqual(self.contar(f"cliente={self.outro_cliente.pk}"), 1)

    def test_filtro_servico(self):
        self.assertEqual(self.contar(f"servico={self.servico.pk}"), 1)

    def test_filtro_id_invalido_400(self):
        r = self.client.get("/api/ordens/?cliente=abc")
        self.assertEqual(r.status_code, 400)

    def test_filtro_veiculos_por_cliente(self):
        r = self.client.get(f"/api/veiculos/?cliente={self.cliente.pk}")
        self.assertEqual(r.data["count"], 1)

    def test_busca_search(self):
        self.assertEqual(self.contar("search=freio"), 1)


class ProtecaoTest(BaseTest):
    def test_apagar_cliente_com_veiculo_409(self):
        r = self.client.delete(f"/api/clientes/{self.cliente.pk}/")
        self.assertEqual(r.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("erro", r.data)
        self.assertTrue(Cliente.objects.filter(pk=self.cliente.pk).exists())

    def test_apagar_veiculo_com_ordem_409(self):
        r = self.client.delete(f"/api/veiculos/{self.veiculo.pk}/")
        self.assertEqual(r.status_code, 409)

    def test_apagar_servico_em_uso_409(self):
        OrdemServico.objects.create(
            ordem=self.ordem, servico=self.servico, valor_cobrado=Decimal("150.00")
        )
        r = self.client.delete(f"/api/servicos/{self.servico.pk}/")
        self.assertEqual(r.status_code, 409)

    def test_apagar_sem_uso_204(self):
        livre = Servico.objects.create(
            nome="Lavagem", descricao="Lavagem completa", valor_padrao=Decimal("40.00")
        )
        self.assertEqual(self.client.delete(f"/api/servicos/{livre.pk}/").status_code, 204)

    def test_apagar_ordem_apaga_itens(self):
        OrdemServico.objects.create(
            ordem=self.ordem, servico=self.servico, valor_cobrado=Decimal("150.00")
        )
        self.assertEqual(self.client.delete(f"/api/ordens/{self.ordem.pk}/").status_code, 204)
        self.assertEqual(OrdemServico.objects.count(), 0)


class NovasEntidadesTest(BaseTest):
    def test_crud_cliente(self):
        dados = {"nome": "Ana", "cpf": "11122233344", "telefone": "98911112222", "email": "ana@email.com"}
        r = self.client.post("/api/clientes/", dados, format="json")
        self.assertEqual(r.status_code, 201)
        url = f"/api/clientes/{r.data['id']}/"
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.patch(url, {"telefone": "98900000000"}, format="json").status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_cpf_invalido_400(self):
        dados = {"nome": "Ana", "cpf": "123", "telefone": "98911112222", "email": "ana@email.com"}
        self.assertEqual(self.client.post("/api/clientes/", dados, format="json").status_code, 400)

    def test_cpf_repetido_400(self):
        dados = {"nome": "Outro", "cpf": "12345678901", "telefone": "98911112222", "email": "o@email.com"}
        self.assertEqual(self.client.post("/api/clientes/", dados, format="json").status_code, 400)

    def test_veiculo_cliente_inexistente_400(self):
        dados = {"placa": "AAA1A11", "marca": "ford", "modelo": "Ka", "ano": 2020, "cor": "azul", "cliente": 9999}
        r = self.client.post("/api/veiculos/", dados, format="json")
        self.assertEqual(r.status_code, 400)

    def test_veiculo_placa_vira_maiuscula(self):
        dados = {"placa": "aaa1a11", "marca": "ford", "modelo": "Ka", "ano": 2020, "cor": "azul", "cliente": self.cliente.pk}
        r = self.client.post("/api/veiculos/", dados, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["placa"], "AAA1A11")

    def test_veiculo_ano_invalido_400(self):
        dados = {"placa": "AAA1A11", "marca": "ford", "modelo": "Ka", "ano": 1800, "cor": "azul", "cliente": self.cliente.pk}
        self.assertEqual(self.client.post("/api/veiculos/", dados, format="json").status_code, 400)

    def test_servico_valor_negativo_400(self):
        dados = {"nome": "X", "descricao": "Teste", "valor_padrao": "-5", "ativo": True}
        self.assertEqual(self.client.post("/api/servicos/", dados, format="json").status_code, 400)


class ResumoTest(BaseTest):
    def test_resumo(self):
        OrdemServico.objects.create(
            ordem=self.ordem, servico=self.servico, valor_cobrado=Decimal("150.00")
        )
        r = self.client.get("/api/ordens/resumo/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["total_ordens"], 1)
        self.assertEqual(r.data["servicos_mais_usados"][0]["servico"], "Troca de oleo")

    def test_resumo_post_405(self):
        self.assertEqual(self.client.post("/api/ordens/resumo/").status_code, 405)

class OpcoesTest(BaseTest):
    def dados_veiculo(self, **extra):
        dados = {"placa": "AAA1A11", "marca": "ford", "modelo": "Ka", "ano": 2020,
                 "cor": "azul", "cliente": self.cliente.pk}
        dados.update(extra)
        return dados

    def test_lista_de_opcoes(self):
        r = self.client.get("/api/opcoes/")
        self.assertEqual(r.status_code, 200)
        valores = [m["valor"] for m in r.data["marcas"]]
        self.assertIn("fiat", valores)
        self.assertIn("outra", valores)
        self.assertIn("azul", [c["valor"] for c in r.data["cores"]])

    def test_marca_da_lista_mostra_nome_bonito(self):
        r = self.client.post("/api/veiculos/", self.dados_veiculo(marca="volkswagen"), format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["marca_nome"], "Volkswagen")
        self.assertEqual(r.data["cor_nome"], "Azul")

    def test_marca_fora_da_lista_400(self):
        r = self.client.post("/api/veiculos/", self.dados_veiculo(marca="Lamborghini"), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("marca", r.data)

    def test_marca_outra_sem_texto_400(self):
        r = self.client.post("/api/veiculos/", self.dados_veiculo(marca="outra"), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("marca_outra", r.data)

    def test_marca_outra_com_texto_201(self):
        r = self.client.post(
            "/api/veiculos/", self.dados_veiculo(marca="outra", marca_outra="Lada"), format="json"
        )
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["marca_nome"], "Lada")

    def test_cor_outra_com_texto_201(self):
        r = self.client.post(
            "/api/veiculos/", self.dados_veiculo(cor="outra", cor_outra="Roxo"), format="json"
        )
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["cor_nome"], "Roxo")

    def test_texto_ignorado_quando_nao_e_outra(self):
        r = self.client.post(
            "/api/veiculos/", self.dados_veiculo(marca="ford", marca_outra="Lixo"), format="json"
        )
        self.assertEqual(r.data["marca_outra"], "")

    def test_patch_de_outra_para_lista_limpa_texto(self):
        r = self.client.post(
            "/api/veiculos/", self.dados_veiculo(marca="outra", marca_outra="Lada"), format="json"
        )
        r = self.client.patch(f"/api/veiculos/{r.data['id']}/", {"marca": "fiat"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["marca_nome"], "Fiat")
        self.assertEqual(r.data["marca_outra"], "")

    def test_patch_para_outra_exige_texto(self):
        r = self.client.patch(f"/api/veiculos/{self.veiculo.pk}/", {"marca": "outra"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_filtro_por_marca(self):
        r = self.client.get("/api/veiculos/?marca=fiat")
        self.assertEqual(r.data["count"], 1)
        r = self.client.get("/api/veiculos/?marca=ford")
        self.assertEqual(r.data["count"], 0)