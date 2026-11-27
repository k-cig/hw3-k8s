# HW-3: HW-2 app (Flask + Redis) on Kubernetes

## 1. Build and push the image (on my computer)

```bash
docker build -t mkcig/hw3-app:1.0 .
docker push mkcig/hw3-app:1.0
```

## 2. Apply (in a Killercoda Kubernetes playground)

```bash
git clone https://github.com/k-cig/hw3-k8s.git && cd hw3-k8s
kubectl create secret generic redis-secret --from-literal=REDIS_PASSWORD=demo-not-a-real-password
kubectl apply --dry-run=client -f k8s/
kubectl apply -f k8s/
```

The Secret is created with a command, so the password is not in the image and not in Git.

## 3. Check

```bash
kubectl get pods                                  # all Pods Running and READY 1/1
kubectl describe pod -l app=app | head -60        # probes, limits, events
kubectl port-forward svc/app 8000:8000 &          # open the app on localhost
curl localhost:8000/visits                        # counter goes up; "pod" shows which copy answered
```

## 4. What I saw

<!-- Kendi gözlemlerin: Pod'lar kaç saniyede Ready oldu, /visits ne döndü, Redis'i durdurunca ne oldu. -->
