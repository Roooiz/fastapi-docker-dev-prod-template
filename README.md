# FastAPI Docker Dev/Prod Starter

Универсальный шаблон для кроссплатформенной разработки (Windows / Linux / macOS) и деплоя FastAPI-приложения в Docker. Конфигурация разделена на две изолированные среды:

- **dev** — горячая перезагрузка кода (`--reload`) через проброс директории `./app` без пересборки образа;
- **prod** — запуск приложения из собранного образа без примонтированных volumes в несколько воркеров.

## Структура проекта

```text
.
├── app/
│   └── main.py              # Точка входа FastAPI и базовые эндпоинты
├── docker-compose.dev.yml   # Конфигурация для локальной разработки
├── docker-compose.prod.yml  # Конфигурация для продакшена
├── Dockerfile               # Сборка образа приложения
├── requirements.txt         # Зависимости Python
├── .dockerignore            # Исключения для контекста сборки Docker
├── .gitignore               # Исключения для Git
└── README.md
```

## Запуск
**Режим разработки (dev)**

Поднимает контейнер на порту 8000 с отслеживанием изменений в `./app`:
```bash
docker compose -f docker-compose.dev.yml up --build -d
```

Остановка и удаление контейнеров:
```bash
docker compose -f docker-compose.dev.yml down
```

**Режим продакшена (prod)**

Собирает образ со «запечённым» кодом и запускает сервер в 4 воркера (количество воркеров можно скорректировать в docker-compose.prod.yml под число ядер CPU):
```bash
docker compose -f docker-compose.prod.yml up --build -d
```

Остановка и удаление контейнеров:
```bash
docker compose -f docker-compose.prod.yml down
```

## Проверка работы
После запуска сервис доступен по адресу `http://localhost:8000`:
- `GET /` — проверка статуса сервиса;
- `GET /items/{item_id}` — получение элемента по ID с опциональным query-параметром q;
- `POST /items/` — создание элемента и расчёт итоговой стоимости (price + tax);
- `http://localhost:8000/docs` — интерактивная документация Swagger UI.
