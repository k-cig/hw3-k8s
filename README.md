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

- All resources were created without errors. At first one app Pod was `0/1`: Redis was not ready yet, so `/ready` returned 503 and the readiness probe kept the Pod out of the Service. A few seconds later all three Pods were `1/1 Running` with 0 restarts.
- Requests to the `app` Service from inside the cluster were answered by both app Pods, but the counter went up as one shared number (7 to 12), because the state is in Redis, not in the app Pods.
- When I scaled Redis to 0, both app Pods became `0/1` and the Service had no endpoints, but they were not restarted (liveness still passed). When Redis came back, they became `1/1` again by themselves.
- Limitation: Redis has no PersistentVolumeClaim, so when the Redis Pod was recreated the counter started again from 1. In Kubernetes a PVC would replace the Compose named volume.
