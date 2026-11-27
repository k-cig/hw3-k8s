# ANSWERS

## 1. Readiness probe vs. liveness probe

A readiness probe asks "is this Pod ready to receive traffic right now?". If it fails, Kubernetes does not touch the Pod; it only removes it from the Service, and when the probe passes again the Pod gets traffic again. A liveness probe asks "is the container still alive?". If it fails, Kubernetes kills the container and restarts it. In my app, readiness checks `/ready` (which needs Redis) and liveness checks `/health` (which only checks the process). When Redis was scaled to 0, both app Pods became `0/1` and the Service had no endpoints, but `RESTARTS` stayed at 0, and they became `1/1` again by themselves when Redis came back.

## 2. Why a Secret is not the same as encryption

A Secret value is only base64 encoded, and base64 is an encoding, not encryption: there is no key, and anyone can decode it with one command (`base64 -d`). So anyone who can read Secrets in the cluster (`kubectl get secret -o yaml`) or run `kubectl exec` in the Pod can see the password. What a Secret gives us is separation: the password is not in the image, not in the code and not in Git. To really protect it, access to Secrets must be limited (RBAC), and encryption must be set up separately.

## 3. What happens when a container crosses its memory limit

When a container uses more memory than its `limits.memory`, the operating system kills it immediately; Kubernetes shows this as `OOMKilled`. Kubernetes then restarts the container. If this keeps happening, the Pod goes into `CrashLoopBackOff` and Kubernetes waits longer before each new restart. CPU is different: a container over its CPU limit is not killed, only slowed down.
