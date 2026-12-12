# Oficina Mecânica - API de Ordens de Serviço

**Projeto Final BackEnd - Entrega 2 - Grupo 08 - Tema 08: Oficina Mecânica**

**Integrantes:**
- Krislayne (Líder / Integrador)
- Pedro (Modelagem)
- Leonardo (API)
- Luis (Qualidade)
- Gersian (Documentação)

## Descrição do problema

Uma oficina mecânica abre uma ordem de serviço para cada carro que recebe. Nesta entrega, o banco
passou a ser MySQL 8.0 rodando em Docker. A oficina cadastra clientes e seus veículos, mantém um
catálogo de serviços, e cada ordem aponta para um veículo e lista os serviços executados.

## Como instalar e rodar

```bash
git clone <URL-DO-REPOSITORIO>
cd <pasta-do-projeto>
cp .env.example .env              # Windows (cmd): copy .env.example .env
# edite o .env e troque as senhas (MYSQL_PASSWORD e DB_PASSWORD devem ser iguais)
docker compose up -d              # aguarde o status "healthy" em: docker compose ps
python -m venv venv
venv\Scripts\activate             # Windows. No Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- API: http://127.0.0.1:8000/api/
- Admin: http://127.0.0.1:8000/admin/
- Testes: `python manage.py test`

## Modelo de dados

| Entidade | Campos | Único |
|---|---|---|
| **Cliente** | nome, cpf, telefone, email | `cpf` |
| **Veiculo** | placa, marca, modelo, ano, cor, cliente (FK) | `placa` |
| **Servico** | nome, descricao, valor_padrao, ativo | `nome` |
| **Ordem** | veiculo (FK), servicos (N:N), descricao_problema, valor_estimado, status, data | - |
| **OrdemServico** | ordem (FK), servico (FK), valor_cobrado | `(ordem, servico)` |

| Relacionamento | Tipo | on_delete | Motivo |
|---|---|---|---|
| `Veiculo.cliente` para Cliente | 1:N | PROTECT | Não apagar cliente com veículos |
| `Ordem.veiculo` para Veiculo | 1:N | PROTECT | Preservar o histórico do veículo |
| `OrdemServico.ordem` para Ordem | 1:N | CASCADE | Itens só existem dentro da ordem |
| `OrdemServico.servico` para Servico | 1:N | PROTECT | Não apagar serviço já cobrado |

`Ordem` e `Servico` formam uma relação N:N pela tabela `OrdemServico`.

## Diagrama ER

```mermaid
erDiagram
    CLIENTE ||--o{ VEICULO : possui
    VEICULO ||--o{ ORDEM : recebe
    ORDEM ||--o{ ORDEM_SERVICO : contem
    SERVICO ||--o{ ORDEM_SERVICO : "e usado em"
```

## Endpoints

| Verbo | Rota | Descrição | Status |
|---|---|---|---|
| GET, POST | `/api/clientes/` | Listar e criar clientes | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/clientes/<id>/` | Detalhar, substituir, alterar, remover | 200, 204 |
| GET, POST | `/api/veiculos/` | Listar e criar veículos | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/veiculos/<id>/` | Detalhar, substituir, alterar, remover | 200, 204 |
| GET, POST | `/api/servicos/` | Listar e criar serviços | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/servicos/<id>/` | Detalhar, substituir, alterar, remover | 200, 204 |
| GET, POST | `/api/ordens/` | Listar e criar ordens | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/ordens/<id>/` | Detalhar, substituir, alterar, remover | 200, 204 |
| POST | `/api/ordens/<id>/concluir/` | Concluir (ordem cancelada retorna 400) | 200 |
| GET | `/api/ordens/resumo/` | Resumo por status e serviços mais usados | 200 |

Filtros em `/api/ordens/`: `?status=`, `?placa=`, `?veiculo=`, `?cliente=`, `?servico=`.

## Exemplo: POST `/api/ordens/`

```json
{
  "veiculo": 1,
  "servicos": [1, 2],
  "descricao_problema": "Barulho estranho no motor",
  "valor_estimado": "350.00"
}
```

Resposta (201):

```json
{
  "id": 1,
  "veiculo": 1,
  "placa": "ABC1D23",
  "cliente_nome": "Joao Silva",
  "servicos": [2, 1],
  "descricao_problema": "Barulho estranho no motor",
  "valor_estimado": "350.00",
  "status": "aberta",
  "data_abertura": "2026-12-09T14:15:41.007756-03:00"
}
```

## Erros

- **400**: dados inválidos, ou id de veículo/serviço inexistente
- **404**: id inexistente
- **405**: verbo não permitido
- **409**: apagar um registro que está em uso (ex.: cliente com veículos)