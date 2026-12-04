    # Roteiro da Apresentação — Grupo 08

## 1. Abertura
- Apresentar o grupo e o projeto: uma API para controlar as ordens de serviço de uma oficina mecânica.
- Dizer as tecnologias: Django, Django REST Framework e SQLite.
- Explicar a divisão do trabalho: Líder, Modelagem, API, Qualidade e Documentação.

## 2. Modelagem
- Mostrar o model `Ordem` e os campos.
- Explicar os 4 status: aberta, em andamento, concluída e cancelada.
- Mostrar as migrations e o `makemigrations` / `migrate`.
- Mostrar o painel admin com filtros e busca (`/admin/`).

## 3. API
- Explicar o serializer e as duas validações: valor não negativo e descrição com no mínimo 10 caracteres.
- Mostrar o `ModelViewSet` (CRUD completo) e o router.
- Mostrar os extras: filtros por `status` e `placa`, `search`, `ordering` e paginação.
- Explicar a ação `concluir` e a rota `resumo`.
- Destacar que `resumo/` fica **antes** do router em `urls.py`, senão o router trata "resumo" como um id e dá 404.

## 4. Demonstração ao vivo
Rodar `python manage.py runserver` e, no Postman, executar nesta ordem:
1. POST criar ordem (201)
2. GET listar (200)
3. PATCH alterar valor (200)
4. POST concluir (200)
5. GET resumo (200)
6. Mostrar um erro: POST com dados inválidos (400) e GET de id inexistente (404)

## 5. Qualidade
- Rodar `python manage.py test` e mostrar os testes passando.
- Mostrar a coleção do Postman organizada em pastas.

## 6. Documentação e encerramento
- Mostrar o README (como rodar, endpoints, exemplos) e a pasta `docs/prints/`.
- Fechar com o que o grupo aprendeu e abrir para perguntas.
