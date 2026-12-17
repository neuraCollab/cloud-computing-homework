# Задание 3: Базовые возможности Kubernetes (backend + frontend)

| Компонент | Реализация | Манифесты |
|-----------|-----------|-----------|
| **Backend** | Python HTTP-сервер на внутреннем порту 8000, отвечает на любой запрос и возвращает имя pod'а. **3 реплики.** Service типа `ClusterIP` — доступен только внутри кластера. | `k8s/backend-deployment.yaml`, `k8s/backend-service.yaml` |
| **Frontend** | nginx на порту 80, проксирует все входящие запросы на `http://backend:8000`. Service типа `NodePort` (30080) — доступен снаружи кластера. | `k8s/frontend-deployment.yaml`, `k8s/frontend-service.yaml`, `k8s/frontend-configmap.yaml` (конфиг nginx) |

Дополнительные файлы: `backend/` (код и Dockerfile backend), `kind-config.yaml` (локальный кластер, NodePort 30080 → порт хоста 8081).

## Запуск (локально, kind)

Нужны: Docker, [kind](https://kind.sigs.k8s.io/), kubectl.

```bash
# 1. кластер (порт 30080 пробрасывается на localhost:8081)
kind create cluster --config kind-config.yaml

# 2. образ backend собираем локально и загружаем в кластер
docker build -t hw-backend:1.0 backend
kind load docker-image hw-backend:1.0 --name hw-k8s

# 3. манифесты
kubectl apply -f k8s/
kubectl rollout status deployment/backend
kubectl rollout status deployment/frontend
```

## Тестирование

```bash
kubectl get pods,svc -o wide                 # 3 pod'а backend + 1 frontend; backend=ClusterIP, frontend=NodePort

# запросы снаружи кластера идут frontend -> backend; в ответе меняется поле "pod" (балансировка по репликам)
for i in 1 2 3 4 5 6; do curl -s http://localhost:8081/hello; echo; done

# отказоустойчивость: удалить pod backend - Deployment создаст новый
kubectl delete pod -l app=backend --wait=false
kubectl get pods -l app=backend
```

## Очистка

```bash
kind delete cluster --name hw-k8s
```

Если используется другой кластер (minikube, облако): запускайте `kubectl apply -f k8s/`, образ `hw-backend:1.0`
нужно будет опубликовать в registry и поменять `image:` в `k8s/backend-deployment.yaml`; внешний адрес —
`minikube service frontend --url` или `EXTERNAL-IP`, если сменить тип frontend Service на `LoadBalancer`.
