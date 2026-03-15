# Usar imagem base do Python
FROM python:3.11-slim

# Definir diretório de trabalho
WORKDIR /app

# Copiar requirements e instalar dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código da aplicação
COPY . .

# Expor porta 5000
EXPOSE 5000

# Comando para rodar em produção (Gunicorn)
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:5000", "--workers", "2"]