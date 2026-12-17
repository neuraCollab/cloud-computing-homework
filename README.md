# Облачные и высокопроизводительные вычисления

Шеребарин Михаил

| Задание | Папка | Состояние |
|---|---|---|
| Облачная ВМ | task1-cloud | http://87.199.131.81/ |
| Docker + PostgreSQL | task2-docker | Проверены API и сохранность данных |
| Kubernetes | task3-k8s | Проверены 3 реплики, доступ через frontend, восстановление pod |
| MSA | task4-msa | Проект, диаграммы и видеоотчёт готовы |
| RabbitMQ | task5-rabbitmq | Проверены обработка, журнал и DLQ |
| CI/CD | .gitlab-ci.yml | Все 5 jobs GitLab pipeline прошли успешно |

## Результаты CI/CD

[Подробный отчёт и ссылки на все jobs](CI_RESULTS_RU.md).

[Успешный GitLab pipeline #3211180970](https://gitlab.com/neuraCollab/cloud-computing-homework/-/pipelines/3211180970).

Статический анализ Ruff прошёл; 4 интеграционных теста прошли. Собраны и опубликованы notes-app, notes-db, backend и rabbitmq-worker в GitLab Container Registry с тегами latest и SHA коммита.

Пример: `docker pull registry.gitlab.com/neuracollab/cloud-computing-homework/notes-app:latest`

[GitHub Actions также прошёл успешно](https://github.com/neuraCollab/cloud-computing-homework/actions/runs/49973688834). Образы GitHub опубликованы в ghcr.io/neuracollab/cloud-homework-notes-app:latest и аналогично notes-db, backend, rabbitmq-worker.

Инструкции запуска находятся в README каждого задания. Результаты локальных проверок находятся в verification.
