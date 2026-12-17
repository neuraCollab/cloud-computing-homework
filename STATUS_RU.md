# Результат подготовки, 17.12.2026

Готово и проверено:
- Docker: POST/GET заметок; запись сохранилась после force-recreate обоих контейнеров.
- Kubernetes: 3 backend-реплики, ответы разных pod через frontend; удалённый pod восстановлен.
- RabbitMQ: успешные вычисления, журнал, сообщения с ошибками в calc.dlq.
- CI: Ruff и 4 интеграционных теста прошли на GitHub.
- CD: опубликованы четыре образа, notes-app успешно скачан из GHCR.
- MSA: проект, Mermaid-диаграммы и личная запись пользователя, 9 мин 31 с. Она заменяет синтезированное видео в текущей версии.

Репозиторий: https://github.com/neuraCollab/cloud-computing-homework
Успешный pipeline: https://github.com/neuraCollab/cloud-computing-homework/actions/runs/49973688834
Registry: https://github.com/neuraCollab?tab=packages&repo_name=cloud-computing-homework

Осталось:
1. Облачное задание теперь выполнено: http://87.199.131.81/ — HTTP 200, /health — ok. Использован существующий VPS PS.kz; nginx получил отдельную конфигурацию для IP.
2. Личная запись уже подготовлена пользователем и загружена вместо синтезированной версии.
3. Если преподаватель требует результат именно GitLab pipeline: импортировать репозиторий в GitLab и запустить готовый .gitlab-ci.yml на runner с privileged dind и TLS volume. Проверенный pipeline сейчас GitHub Actions.
4. Указать ФИО и группу в письме, отправить преподавателю. Письмо не отправлялось.

Исходная папка OneDrive не изменялась. Для проверок созданы отдельные Compose-проекты cloud-hw2 и cloud-hw5. После проверки они остановлены, том PostgreSQL сохранён. Существующий кластер hw-k8s оставлен работающим.


