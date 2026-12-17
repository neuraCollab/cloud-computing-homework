# Задание 2: Основы контейнеризации

Сеть из двух Docker-контейнеров:

| Контейнер | Назначение | Порт |
|-----------|-----------|------|
| `db`  | PostgreSQL 16, данные в именованном томе `pgdata` | 5432 (только внутри сети) |
| `app` | Точка входа: Flask REST API (`/notes`, `/health`) | 8000 → хост 8080 (меняется через `APP_PORT`) |

Приложение запрашивает данные из БД; данные не пропадают при перезапуске контейнеров,
потому что лежат в томе `pgdata`.

## Запуск

```bash
docker compose up -d --build
```

## Тестирование

```bash
# 1. health
curl http://localhost:8080/health

# 2. записать данные
curl -X POST http://localhost:8080/notes -H "Content-Type: application/json" -d '{"text":"hello docker"}'

# 3. прочитать данные из БД через точку входа
curl http://localhost:8080/notes

# 4. проверить сохранность данных: пересоздать контейнеры (том остаётся)
docker compose down
docker compose up -d
curl http://localhost:8080/notes     # запись "hello docker" на месте
```

Полная очистка (вместе с данными): `docker compose down -v`.

## Docker Hub (опционально)

```bash
docker build -t <user>/notes-app:1.0 ./app
docker push <user>/notes-app:1.0
```
