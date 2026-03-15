# Meu App Flask

Este é um aplicativo Flask simples para aprender sobre utilização de Linux, Docker e troubleshooting de logs em produção.

## Estrutura do Projeto

- `app.py`: Código principal da aplicação Flask.
- `requirements.txt`: Dependências Python.
- `Dockerfile`: Para containerizar a aplicação.
- `docker-compose.yml`: Para facilitar a execução com Docker Compose.
- `flask.log`: Arquivo de logs (gerado automaticamente).

## Funcionalidades

- Rota `/`: Página inicial com HTML renderizado.
- Rota `/sobre`: Página sobre.
- Rota `/health`: Verificação de saúde (retorna JSON com status OK).
- Rota `/users`: Lista usuários do banco de dados.
- Rota `/add_user/<name>`: Adiciona usuário ao banco.
- Rota `/metrics`: Métricas Prometheus para monitoramento.

## Banco de Dados

Usa SQLite com SQLAlchemy para persistência simples. Tabela `User` com id e name.

## Monitoramento

Métricas Prometheus em `/metrics` para contar requisições por endpoint/status.

## CI/CD

Pipeline GitHub Actions para testes, build Docker e deploy básico.

## Como Executar

### Localmente (Linux/WSL)

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

2. Execute a aplicação:
   ```bash
   python app.py
   ```

3. Acesse em http://localhost:5000

### Com Docker

1. Construa e execute com Docker Compose:
   ```bash
   docker-compose up --build
   ```

2. Acesse em http://localhost:5000

## Troubleshooting de Logs

- Os logs são salvos em `flask.log` com rotação (máximo 10KB, 3 backups).
- Verifique o arquivo `flask.log` para analisar acessos e erros.
- Use `tail -f flask.log` no Linux para acompanhar logs em tempo real.
- Para problemas de produção, monitore o endpoint `/health` e verifique logs por erros como "ERROR" ou "WARNING".

## Aprendizado

- **Linux**: Execute comandos no terminal WSL (Ubuntu) para gerenciar arquivos, processos e logs.
- **Docker**: Use containers para isolamento e fácil deploy.
- **Troubleshooting**: Analise logs para identificar problemas, como acessos inesperados ou falhas.
## Teste de Salvamento
Editado com sucesso em [data atual].
