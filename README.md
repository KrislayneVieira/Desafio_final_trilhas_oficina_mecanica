# Oficina Mecânica — API de Ordens de Serviço (Grupo 08)

API REST para gerenciar ordens de serviço de uma oficina mecânica, feita com **Django** e **Django REST Framework**.

## Tecnologias

- Python 3
- Django 6.1.3
- Django REST Framework 3.18.3
- SQLite (banco padrão do Django)

## Como rodar o projeto

```bash
# 1. Clonar o repositório
git clone <https://github.com/KrislayneVieira/Desafio_final_trilhas_oficina_mecanica.gitURL_DO_REPOSITORIO>
cd Desafio_final_trilhas_oficina_mecanica

# 2. Criar e ativar o ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Criar o banco de dados
python manage.py migrate

# 5. (Opcional) Criar um superusuário para o /admin
python manage.py createsuperuser

# 6. Subir o servidor
python manage.py runserver
```

A API fica em `http://127.0.0.1:8000/api/` e o painel admin em `http://127.0.0.1:8000/admin/`.

## Modelo de dados — `Ordem`

| Campo | Tipo | Observação |
|---|---|---|
| `id` | inteiro | gerado automaticamente |
| `cliente_nome` | texto (até 100) | obrigatório |
| `placa` | texto (até 8) | obrigatório |
| `descricao_problema` | texto | mínimo de 10 caracteres |
| `valor_estimado` | decimal (10,2) | não pode ser negativo |
| `status` | texto | `aberta` (padrão), `em_andamento`, `concluida`, `cancelada` |
| `data_abertura` | data/hora | gerada automaticamente |

As ordens são listadas da mais recente para a mais antiga.

## Endpoints

Base: `http://127.0.0.1:8000/api`

| Método | Rota | Descrição | Sucesso |
|---|---|---|---|
| GET | `/ordens/` | Lista as ordens (paginada, 10 por página) | 200 |
| POST | `/ordens/` | Cria uma ordem | 201 |
| GET | `/ordens/{id}/` | Detalha uma ordem | 200 |
| PUT | `/ordens/{id}/` | Substitui a ordem inteira | 200 |
| PATCH | `/ordens/{id}/` | Altera campos específicos | 200 |
| DELETE | `/ordens/{id}/` | Remove a ordem | 204 |
| POST | `/ordens/{id}/concluir/` | Marca a ordem como concluída | 200 |
| GET | `/ordens/resumo/` | Total de ordens, total por status e soma dos valores estimados | 200 |

### Filtros, busca e ordenação (na listagem)

| Parâmetro | Exemplo | O que faz |
|---|---|---|
| `status` | `/ordens/?status=aberta` | Filtra pelo status |
| `placa` | `/ordens/?placa=ABC1D23` | Filtra pela placa (sem diferenciar maiúsculas/minúsculas) |
| `search` | `/ordens/?search=motor` | Busca em nome do cliente, placa e descrição |
| `ordering` | `/ordens/?ordering=-valor_estimado` | Ordena por `data_abertura` ou `valor_estimado` (`-` = decrescente) |
| `page` | `/ordens/?page=2` | Navega entre as páginas |

Os filtros podem ser combinados, por exemplo `/ordens/?status=aberta&placa=ABC1D23`.

## Exemplos

**Criar uma ordem** — `POST /api/ordens/`

```json
{
  "cliente_nome": "Joao Silva",
  "placa": "ABC1D23",
  "descricao_problema": "Barulho estranho no motor",
  "valor_estimado": "350.00"
}
```

**Resposta (201)**

```json
{
  "id": 1,
  "cliente_nome": "Joao Silva",
  "placa": "ABC1D23",
  "descricao_problema": "Barulho estranho no motor",
  "valor_estimado": "350.00",
  "status": "aberta",
  "data_abertura": "2026-12-02T19:30:00-03:00"
}
```

**Concluir uma ordem** — `POST /api/ordens/1/concluir/` devolve a ordem com `"status": "concluida"`.

**Resumo** — `GET /api/ordens/resumo/`

```json
{
  "total_ordens": 3,
  "por_status": { "aberta": 1, "em_andamento": 1, "concluida": 1, "cancelada": 0 },
  "valor_estimado_total": "1250.00"
}
```

## Regras de validação e erros

| Situação | Código |
|---|---|
| `valor_estimado` negativo | 400 |
| `descricao_problema` com menos de 10 caracteres | 400 |
| Concluir uma ordem cancelada | 400 (`{"erro": "Ordem cancelada nao pode ser concluida."}`) |
| ID inexistente | 404 |
| Verbo não permitido (ex.: `DELETE /ordens/resumo/`) | 405 |

## Testes automatizados

```bash
python manage.py test
```

Os testes (`ordens/tests.py`) cobrem listagem, criação, validações, detalhe 404, PUT/PATCH, DELETE, filtros, ação `concluir`, erro 405 e `resumo`.

## Coleção do Postman

Importe o arquivo `docs/colecao/oficina.postman_collection.json` no Postman. A variável `base_url` já vem como `http://127.0.0.1:8000/api`. A coleção tem as pastas **CRUD**, **Filtros e extras**, **Ação extra e rota auxiliar** e **Erros**.

## Prints

Capturas de tela da API rodando localmente. 

Tela das Ordens Criadas
<img width="1600" height="900" alt="image" src="https://github.com/user-attachments/assets/2a0d71f8-c7d7-476d-b7f9-a0a706a2e634" />

Todos os arquivos estão em docs/colecao/prints.

## Estrutura do projeto

```
├── manage.py
├── requirements.txt
├── config/            # configurações do Django (settings, urls)
├── ordens/            # app principal
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
└── docs/
    ├── colecao/       # coleção do Postman
    └── prints/        # capturas de tela
```

## Equipe — Grupo 08

| Líder |
|:---:|
| **Krislayne Rawane Silva Vieira** |

| Integrantes |
|:---:|
| Leonardo Fonteles Vasconcelos |
| Gersian Marcus Silva da Silva |
| Luis Eduardo Silva Soares |
| Pedro Vinicius Rodrigues Monteiro |
