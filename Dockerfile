# Универсальный Dockerfile (поддерживает и dev, и prod)
# Мы можем сделать так, чтобы в Dockerfile зависимости ставились стандартно,
# а сам режим запуска (разработка с volumes или продакшн с запеченным кодом)
# управлялся из docker-compose и аргументов команды.
FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения (нужно для prod, в dev перекроется volume)
COPY . .

# Команда по умолчанию для production (без --reload)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
