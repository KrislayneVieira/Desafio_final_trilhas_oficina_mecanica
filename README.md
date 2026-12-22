# Oficina Mecânica — API de Ordens de Serviço (Entrega 2: MySQL + Docker)

**Projeto Final BackEnd · Grupo 08 · Tema 08: Oficina Mecânica**

**Integrantes:**
- Krislayne (Líder / Integrador)
- Luis (Modelagem)
- Leonardo (API)
- Pedro (Qualidade)
- Marcus (Documentação)

## Descrição do problema

Uma oficina mecânica abre uma ordem de serviço para cada carro que recebe. Na Entrega 2, o banco deixou de ser o SQLite e passou a ser **MySQL 8.0 rodando em Docker**. A oficina agora cadastra **clientes** e seus **veículos**, mantém um catálogo de **serviços** e cada ordem passa a apontar para um veículo e a listar os serviços executados.

## Tecnologias

Python 3.12, Django 5.2 (LTS), Django REST Framework, MySQL 8.0, Docker Compose, python-dotenv, mysqlclient.

> **Por que Django 5.2 e não 6.x?** O Django 6.1 exige MySQL 8.4 ou mais novo. O enunciado manda usar `mysql:8.0`, e o Django 5.2 LTS suporta MySQL 8.0.11+.

## Como rodar do zero

Pré-requisitos: Python 3.12+, Git e Docker Desktop (ou Docker Engine) instalados. **Não instale o MySQL na máquina.**

```bash
# 1. Clonar o repositório
git clone [https://github.com/KrislayneVieira/Desafio_final_trilhas_oficina_mecanica](https://github.com/KrislayneVieira/Desafio_final_trilhas_oficina_mecanica)

# 2. Criar o .env a partir do exemplo e TROCAR AS SENHAS
cp .env.example .env            # Windows (cmd): copy .env.example .env
# edite o .env: use a MESMA senha em MYSQL_PASSWORD e DB_PASSWORD

# 3. Subir o banco
docker compose up -d
docker compose ps               # aguarde o status "healthy" (cerca de 30 s na 1a vez)

# 4. Ambiente virtual e dependências
python -m venv venv
venv\Scripts\activate           # Windows (PowerShell)
source venv/bin/activate        # Mac/Linux
pip install -r requirements.txt

# 5. Criar as tabelas, o superusuário e subir a API
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- **API:** http://127.0.0.1:8000/api/
- **Admin:** http://127.0.0.1:8000/admin/
- **Testes:** `python manage.py test`
- **Conferir migrations pendentes:** `python manage.py makemigrations --check`

> No PowerShell, se o `venv` for bloqueado: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
> No Linux, se o `mysqlclient` não instalar: `sudo apt install libmysqlclient-dev pkg-config build-essential python3-dev`.

### Variáveis de ambiente (`.env`)

O arquivo `.env` **não** vai para o Git (está no `.gitignore`). O `.env.example` mostra as variáveis sem senhas reais. A aplicação usa o usuário `MYSQL_USER` (**nunca o root**).

### Banco de testes

O Django cria um banco `test_...` ao rodar `manage.py test`. O script `docker/init/01-permissoes-teste.sql` dá essa permissão ao usuário da aplicação. Ele só executa na **primeira** criação do volume. Se o volume já existia: `docker compose down -v` (apaga os dados) e `docker compose up -d`.

## Conexão no DBeaver

1. *Nova conexão* → **MySQL**.
2. Host `127.0.0.1`, porta `3306` (ou a de `MYSQL_PORT`), banco `desafio_db`, usuário e senha do `.env`.
3. Se pedir, em *Driver properties* defina `allowPublicKeyRetrieval=true`.

---

![Tela inicial da API](docs/colecao/prints/tela_api.png)

![Endpoint de Clientes](docs/colecao/prints/tela_api_clientes.png)

![Endpoint de Veículos](docs/colecao/prints/tela_api_veiculos.png)

![Endpoint de Serviços](docs/colecao/prints/tela_api_servicos.png)

![Endpoint de Ordens](docs/colecao/prints/tela_api_ordens.png)

---

## Diagrama ER

```mermaid
erDiagram
    CLIENTE ||--o{ VEICULO : "possui"
    VEICULO ||--o{ ORDEM : "recebe"
    ORDEM ||--o{ ORDEM_SERVICO : "contem"
    SERVICO ||--o{ ORDEM_SERVICO : "e usado em"

    CLIENTE {
        bigint id PK
        varchar nome
        varchar cpf UK
        varchar telefone
        varchar email
    }
    VEICULO {
        bigint id PK
        varchar placa UK
        varchar marca
        varchar modelo
        int ano
        varchar cor
        bigint cliente_id FK
    }
    SERVICO {
        bigint id PK
        varchar nome UK
        text descricao
        decimal valor_padrao
        bool ativo
    }
    ORDEM {
        bigint id PK
        bigint veiculo_id FK
        text descricao_problema
        decimal valor_estimado
        varchar status
        datetime data_abertura
    }
    ORDEM_SERVICO {
        bigint id PK
        bigint ordem_id FK
        bigint servico_id FK
        decimal valor_cobrado
    }
```

`Ordem` ↔ `Servico` é **N:N**, pela tabela intermediária `OrdemServico` (`through=`), que guarda o `valor_cobrado` de cada serviço naquela ordem.

## Entidades e relacionamentos

| Entidade | Campos | Único | Ordenação |
| :--- | :--- | :--- | :--- |
| **Cliente** | nome, cpf, telefone, email | `cpf` | `nome` |
| **Veiculo** | placa, marca, marca_outra, modelo, ano, cor, cor_outra, cliente (FK) | `placa` | `placa` |
| **Servico** | nome, descricao, valor_padrao (Decimal), ativo | `nome` | `nome` |
| **Ordem** (principal) | veiculo (FK), servicos (N:N), descricao_problema, valor_estimado (Decimal), status (choices), data_abertura | — | `-data_abertura` |
| **OrdemServico** (intermediária) | ordem (FK), servico (FK), valor_cobrado (Decimal) | `(ordem, servico)` | `id` |

| Relacionamento | Tipo | `on_delete` | `related_name` | Motivo |
| :--- | :--- | :--- | :--- | :--- |
| `Veiculo.cliente` → Cliente | 1:N | **PROTECT** | `veiculos` | Não se apaga um cliente que tem veículos cadastrados |
| `Ordem.veiculo` → Veiculo | 1:N | **PROTECT** | `ordens` | O histórico de ordens do veículo não pode sumir |
| `OrdemServico.ordem` → Ordem | 1:N | **CASCADE** | `itens` | Os itens só existem dentro da ordem: apagou a ordem, saem os itens |
| `OrdemServico.servico` → Servico | 1:N | **PROTECT** | `itens` | Não se apaga um serviço que já foi cobrado em alguma ordem |

Apagar um registro protegido devolve **409** com mensagem clara (e não 500).

## Listas de opções (marca, cor e status)

Marca e cor do veículo e o status da ordem são **listas de opções** (`choices`). No navegador, em `/api/veiculos/`, o formulário mostra caixas de seleção. Se o valor não estiver na lista, a pessoa escolhe **Outra** e escreve o nome em `marca_outra` ou `cor_outra`.

- A lista completa para montar telas fica em `GET /api/opcoes/`.
- Escolher `"outra"` sem preencher o texto devolve **400** com mensagem clara.
- Se não for `"outra"`, o texto digitado é descartado.
- `marca_nome` e `cor_nome` (somente leitura) trazem o nome pronto para exibir.
- Filtro: `GET /api/veiculos/?marca=fiat`.

```json
{
  "placa": "LAD1A11",
  "marca": "outra",
  "marca_outra": "Lada",
  "modelo": "Niva",
  "ano": 2010,
  "cor": "outra",
  "cor_outra": "Roxo",
  "cliente": 1
}
```

## Endpoints

| Verbo | Rota | Descrição | Sucesso |
| :--- | :--- | :--- | :--- |
| GET / POST | `/api/clientes/` | Listar / criar clientes (`?search=`) | 200 / 201 |
| GET / PUT / PATCH / DELETE | `/api/clientes/<id>/` | Detalhar / substituir / alterar / remover | 200 / 200 / 200 / 204 |
| GET / POST | `/api/veiculos/` | Listar / criar veículos (`?cliente=`, `?search=`) | 200 / 201 |
| GET / PUT / PATCH / DELETE | `/api/veiculos/<id>/` | Detalhar / substituir / alterar / remover | 200 / 200 / 200 / 204 |
| GET / POST | `/api/servicos/` | Listar / criar serviços (`?search=`) | 200 / 201 |
| GET / PUT / PATCH / DELETE | `/api/servicos/<id>/` | Detalhar / substituir / alterar / remover | 200 / 200 / 200 / 204 |
| GET | `/api/ordens/` | Listar ordens. Filtros: `?status=`, `?placa=`, `?veiculo=`, `?cliente=`, `?servico=`, `?search=`, `?ordering=` | 200 |
| POST | `/api/ordens/` | Criar ordem (envia `veiculo` e, opcionalmente, `servicos`) | 201 |
| GET / PUT / PATCH / DELETE | `/api/ordens/<id>/` | Detalhar / substituir / alterar / remover | 200 / 200 / 200 / 204 |
| POST | `/api/ordens/<id>/concluir/` | Concluir (cancelada retorna 400) | 200 |
| GET | `/api/ordens/resumo/` | Resumo por status e serviços mais usados (`@api_view`) | 200 |

**Erros:** 400 (dados inválidos, id de veículo/serviço inexistente, filtro com id não numérico), 404 (id inexistente), 405 (verbo não permitido), **409** (apagar registro em uso).

## Exemplos de requisição e resposta

### POST `/api/clientes/` → 201
```json
{ "nome": "Joao Silva", "cpf": "12345678901", "telefone": "98999990000", "email": "joao@email.com" }
```
```json
{ "id": 1, "nome": "Joao Silva", "cpf": "12345678901", "telefone": "98999990000", "email": "joao@email.com" }
```

### POST `/api/veiculos/` → 201
```json
{ "placa": "ABC1D23", "marca": "fiat", "modelo": "Uno", "ano": 2015, "cor": "prata", "cliente": 1 }
```
```json
{
  "id": 1, "placa": "ABC1D23",
  "marca": "fiat", "marca_outra": "", "marca_nome": "Fiat",
  "modelo": "Uno", "ano": 2015,
  "cor": "prata", "cor_outra": "", "cor_nome": "Prata",
  "cliente": 1
}
```

### POST `/api/servicos/` → 201
```json
{ "nome": "Troca de oleo", "descricao": "Oleo e filtro", "valor_padrao": "150.00", "ativo": true }
```
```json
{ "id": 1, "nome": "Troca de oleo", "descricao": "Oleo e filtro", "valor_padrao": "150.00", "ativo": true }
```

### POST `/api/ordens/` (recurso principal com chave estrangeira e N:N) → 201
```json
{
  "veiculo": 1,
  "servicos": [1, 2],
  "descricao_problema": "Barulho estranho no motor",
  "valor_estimado": "350.00"
}
```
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
`placa` e `cliente_nome` são somente leitura e vêm do veículo. Ao gravar os serviços, o `valor_cobrado` de cada item recebe o `valor_padrao` do serviço.

### GET `/api/ordens/?cliente=1` (filtro pelo relacionamento) → 200
```json
{
  "count": 1, "next": null, "previous": null,
  "results": [
    { "id": 1, "veiculo": 1, "placa": "ABC1D23", "cliente_nome": "Joao Silva",
      "servicos": [2, 1], "descricao_problema": "Barulho estranho no motor",
      "valor_estimado": "350.00", "status": "aberta",
      "data_abertura": "2026-12-09T14:15:41.007756-03:00" }
  ]
}
```

### PATCH `/api/ordens/1/` (trocar os serviços) → 200
```json
{ "servicos": [1] }
```

### POST `/api/ordens/1/concluir/` → 200
Retorna a ordem com `"status": "concluida"`. Ordem cancelada devolve `400`:
```json
{ "erro": "Ordem cancelada não pode ser concluída." }
```

### GET `/api/ordens/resumo/` → 200
```json
{
  "total_ordens": 1,
  "por_status": { "aberta": 0, "em_andamento": 0, "concluida": 1, "cancelada": 0 },
  "valor_estimado_total": 350.0,
  "servicos_mais_usados": [
    { "servico": "Alinhamento", "total": 1 },
    { "servico": "Troca de oleo", "total": 1 }
  ]
}
```

### Exemplos de erro

**400** — `POST /api/ordens/` com veículo inexistente:
```json
{ "veiculo": ["Pk inválido \"999\" - objeto não existe."] }
```

**400** — `POST /api/clientes/` com CPF inválido:
```json
{ "cpf": ["O CPF deve ter exatamente 11 dígitos numéricos."] }
```

**409** — `DELETE /api/clientes/1/` (cliente com veículos):
```json
{ "erro": "Não é possível apagar o cliente: ele possui veículos cadastrados." }
```

**409** — `DELETE /api/veiculos/1/` (veículo com ordens):
```json
{ "erro": "Não é possível apagar o veículo: ele possui ordens de serviço." }
```

## Admin

Os models `Cliente`, `Veiculo`, `Servico` e `Ordem` estão registrados com `list_display`, `list_filter` e `search_fields`. Como extra, o admin tem *inlines*: veículos dentro do cliente e serviços dentro da ordem. O superusuário é criado localmente com `createsuperuser`.

## Testes

```bash
python manage.py test
```
48 testes cobrindo: os 6 verbos, as validações, o 400 de chave estrangeira inexistente, o 404, o 405, os filtros pelos relacionamentos, o N:N (criar, trocar e manter serviços), o `concluir`, o `resumo` e o **409** ao apagar registros em uso.

## Backup e restauração (extra)

```bash
# backup (use cmd ou Git Bash; o PowerShell grava o arquivo em outra codificação)
docker exec mysql-desafio sh -c 'mysqldump -u root -p"$MYSQL_ROOT_PASSWORD" desafio_db' > backup.sql

# restauração
docker exec -i mysql-desafio sh -c 'mysql -u root -p"$MYSQL_ROOT_PASSWORD" desafio_db' < backup.sql
```
O `root` é usado só nesses comandos de administração, dentro do container. A aplicação usa o usuário comum.

## Estrutura do projeto

```text
config/                 # configurações (settings lê o .env)
ordens/                 # app principal
  models.py             # Cliente, Veiculo, Servico, Ordem, OrdemServico
  serializers.py
  views.py              # viewsets, ação concluir, resumo, tratamento do 409
  urls.py               # DefaultRouter + rota auxiliar
  admin.py
  tests.py
  migrations/
docker/init/            # permissões do banco de testes
docs/                   # prints e coleção de requisições
docker-compose.yml
.env.example
requirements.txt
manage.py
```

---

<div align="center">
  <p>Muito obrigada por dedicar seu tempo para avaliar o nosso trabalho! 💜✨</p>
  <p><em>Feito com muito carinho, café e dedicação pelo Grupo 08 ☕💻</em></p>
</div>