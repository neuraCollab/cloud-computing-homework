# Результаты CI/CD

Шеребарин Михаил · 17.12.2026

GitLab pipeline #3211180970 завершился успешно.

Запуск: https://gitlab.com/neuraCollab/cloud-computing-homework/-/pipelines/3211180970
Коммит: 42fd3a3eef7cfdde734a0e7b199331a0ce0d3503
Время выполнения jobs суммарно по pipeline: 71 с.

| Job | Результат | Ссылка |
|---|---|---|
| test | success | https://gitlab.com/neuraCollab/cloud-computing-homework/-/jobs/19065245592 |
| publish notes-app | success | https://gitlab.com/neuraCollab/cloud-computing-homework/-/jobs/19065245593 |
| publish notes-db | success | https://gitlab.com/neuraCollab/cloud-computing-homework/-/jobs/19065245594 |
| publish backend | success | https://gitlab.com/neuraCollab/cloud-computing-homework/-/jobs/19065245595 |
| publish rabbitmq-worker | success | https://gitlab.com/neuraCollab/cloud-computing-homework/-/jobs/19065245596 |

Ruff: All checks passed. Интеграционные тесты: 4 из 4, OK (0.066 с). Проверены запись и чтение заметок через API с PostgreSQL, отклонение пустого ввода, health endpoint и недоступность БД.

Docker-in-Docker собрал и опубликовал четыре образа с тегами latest и SHA коммита:

- registry.gitlab.com/neuracollab/cloud-computing-homework/notes-app:latest
- registry.gitlab.com/neuracollab/cloud-computing-homework/notes-db:latest
- registry.gitlab.com/neuracollab/cloud-computing-homework/backend:latest
- registry.gitlab.com/neuracollab/cloud-computing-homework/rabbitmq-worker:latest

Контейнерный реестр: https://gitlab.com/neuraCollab/cloud-computing-homework/container_registry

Ранее также успешно выполнен GitHub Actions: https://github.com/neuraCollab/cloud-computing-homework/actions/runs/49973688834
