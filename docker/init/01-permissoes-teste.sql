-- O Django cria um banco "test_..." para rodar os testes.
-- Este script da permissao ao usuario da aplicacao (que NAO e o root) para isso.
-- Se voce mudar MYSQL_USER no .env, troque o nome aqui tambem.
-- So roda na PRIMEIRA criacao do volume (docker compose down -v para refazer).
GRANT ALL PRIVILEGES ON `test\_%`.* TO 'desafio_user'@'%';
FLUSH PRIVILEGES;
