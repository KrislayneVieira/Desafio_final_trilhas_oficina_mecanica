from rest_framework import status
from rest_framework.test import APITestCase

from .models import Ordem

DADOS = {
    "cliente_nome": "Joao Silva",
    "placa": "ABC1D23",
    "descricao_problema": "Barulho estranho no motor",
    "valor_estimado": "350.00",
}


class OrdemAPITest(APITestCase):
    def setUp(self):
        self.ordem = Ordem.objects.create(**DADOS)

    def test_listar_200(self):
        r = self.client.get("/api/ordens/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_criar_201(self):
        r = self.client.post("/api/ordens/", DADOS, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_criar_valor_negativo_400(self):
        r = self.client.post("/api/ordens/", {**DADOS, "valor_estimado": "-1"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_criar_descricao_curta_400(self):
        r = self.client.post("/api/ordens/", {**DADOS, "descricao_problema": "curta"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_detalhar_404(self):
        r = self.client.get("/api/ordens/9999/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_e_patch_200(self):
        url = f"/api/ordens/{self.ordem.pk}/"
        self.assertEqual(self.client.put(url, {**DADOS, "cliente_nome": "Maria"}, format="json").status_code, 200)
        self.assertEqual(self.client.patch(url, {"status": "em_andamento"}, format="json").status_code, 200)

    def test_delete_204(self):
        r = self.client.delete(f"/api/ordens/{self.ordem.pk}/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_filtros(self):
        Ordem.objects.create(**{**DADOS, "placa": "XYZ9K88", "status": "concluida"})
        r = self.client.get("/api/ordens/?status=concluida")
        self.assertEqual(r.data["count"], 1)
        r = self.client.get("/api/ordens/?placa=abc1d23")
        self.assertEqual(r.data["count"], 1)

    def test_concluir_ok(self):
        r = self.client.post(f"/api/ordens/{self.ordem.pk}/concluir/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["status"], "concluida")

    def test_concluir_cancelada_400(self):
        self.ordem.status = "cancelada"
        self.ordem.save()
        r = self.client.post(f"/api/ordens/{self.ordem.pk}/concluir/")
        self.assertEqual(r.status_code, 400)

    def test_verbo_nao_permitido_405(self):
        r = self.client.put("/api/ordens/")
        self.assertEqual(r.status_code, 405)

    def test_resumo(self):
        r = self.client.get("/api/ordens/resumo/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["total_ordens"], 1)
