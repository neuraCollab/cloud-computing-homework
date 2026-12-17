# Задание 5: Приложение с RabbitMQ

Простое приложение, которое генерирует и потребляет данные через RabbitMQ. Развёртывание — Docker Compose.

```
producer ──(exchange calc.tasks, direct, routing key = операция)──► calc.tasks.queue ──► consumer ──► logs/results.log
                                                                          │ nack (requeue=false)
                                                                          ▼
                                                            exchange calc.dlx ──► calc.dlq  (DLQ)
```

| Сервис | Что делает |
|--------|-----------|
| `rabbitmq` | RabbitMQ 3.13 с management UI (http://localhost:15672, guest/guest) |
| `producer` | Каждые 2 с отправляет задачу `{id, op, a, b}`; **маршрутизация** через direct-exchange `calc.tasks`, routing key = операция (`add`, `sub`, `mul`, `div`, `sqrt`) |
| `consumer` | Выполняет операцию и пишет результат в журнал `logs/results.log`. Если операция завершилась неудачей (деление на ноль, корень из отрицательного числа, некорректное сообщение) — отклоняет сообщение (`basic_nack`, `requeue=false`), и оно попадает в очередь **DLQ** `calc.dlq` |

## Запуск

```bash
docker compose up -d --build
```

## Тестирование

```bash
# результаты обработки (журнал на хосте) и логи сервисов
tail -f logs/results.log
docker compose logs -f producer consumer

# отправить заведомо неудачные задачи (через management API)
curl -s -u guest:guest -H "content-type: application/json" -X POST \
  http://localhost:15672/api/exchanges/%2F/calc.tasks/publish \
  -d '{"properties":{},"routing_key":"div","payload":"{\"id\":9001,\"op\":\"div\",\"a\":5,\"b\":0}","payload_encoding":"string"}'

# в журнале появится строка FAILED ... -> DLQ; проверить содержимое DLQ
grep FAILED logs/results.log
curl -s -u guest:guest -H "content-type: application/json" -X POST \
  http://localhost:15672/api/queues/%2F/calc.dlq/get \
  -d '{"count":10,"ackmode":"ack_requeue_true","encoding":"auto"}'
# либо в UI: http://localhost:15672 -> Queues -> calc.dlq -> Get messages
```

Producer генерирует `b = 0` и отрицательные `a`, поэтому часть случайных задач (`div`, `sqrt`) тоже закончится в DLQ.

## Остановка

```bash
docker compose down        # логи в ./logs остаются на хосте
```
