# Облачные и высокопроизводительные вычисления

| Задание | Папка | Состояние |
|---|---|---|
| 1. Облачная ВМ | task1-cloud | cloud-init готов; требуется развёртывание ВМ |
| 2. Docker + БД | task2-docker | Проверены API и сохранность после пересоздания контейнеров |
| 3. Kubernetes | task3-k8s | Проверены 3 реплики, NodePort, восстановление pod |
| 4. MSA | task4-msa | Проект и диаграммы готовы; требуется запись видео |
| 5. RabbitMQ | task5-rabbitmq | Проверены обработка, журнал и DLQ |
| 6. CI/CD | .gitlab-ci.yml и .github/workflows/ci.yml | Анализ, тесты, публикация образов |

Результаты запусков: https://github.com/neuraCollab/cloud-computing-homework/actions

Все работы находятся в одном репозитории. Инструкции запуска — в README каждой папки.
Фактические результаты локальной проверки 17.12.2026 находятся в verification.

## CI/CD
GitHub Actions запускает PostgreSQL, статический анализ Ruff, четыре интеграционных теста API и публикацию четырёх Docker-образов в GHCR. Тесты проверяют запись/чтение настоящей БД, пустой ввод, health endpoint и недоступность БД.

Образы после успешной публикации:
- ghcr.io/neuracollab/cloud-homework-notes-app:latest
- ghcr.io/neuracollab/cloud-homework-notes-db:latest
- ghcr.io/neuracollab/cloud-homework-backend:latest
- ghcr.io/neuracollab/cloud-homework-rabbitmq-worker:latest

Каждый образ также получает тег commit SHA.

GitLab-конфигурация выполняет те же стадии и публикует в GitLab Container Registry. Нужен Docker executor с privileged Docker-in-Docker и общим томом /certs/client для TLS. На GitLab pipeline не запускался: в этой сессии доступен аккаунт GitHub. Работу GitLab Runner следует проверить после импорта проекта.

Официальная документация:
- https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images
- https://docs.gitlab.com/ci/docker/docker_in_docker/
