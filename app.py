import os

import redis
from flask import Flask, jsonify, request

app = Flask(__name__)

# All configuration comes from environment variables
# (in Kubernetes: from a ConfigMap and a Secret).
APP_GREETING = os.environ.get("APP_GREETING", "Hello")

# The app finds Redis by its Service name ("redis"), not by IP.
# The client connects lazily, on the first command.
store = redis.Redis(
    host=os.environ.get("REDIS_HOST", "redis"),
    port=int(os.environ.get("REDIS_PORT", "6379")),
    password=os.environ.get("REDIS_PASSWORD") or None,
    decode_responses=True,
    socket_timeout=2,
    socket_connect_timeout=2,
)


@app.get("/health")
def health():
    # Liveness: "is the process alive?" Does not check Redis on purpose,
    # so a Redis problem does not make Kubernetes restart the app.
    return jsonify(status="ok")


@app.get("/ready")
def ready():
    # Readiness: "can this Pod serve requests right now?"
    # Only ready when Redis answers; otherwise the Service sends no traffic here.
    try:
        store.ping()
    except redis.RedisError:
        return jsonify(status="not ready", redis="unreachable"), 503
    return jsonify(status="ready")


@app.get("/greet")
def greet():
    name = request.args.get("name", "World")
    return jsonify(message=f"{APP_GREETING}, {name}!")


@app.get("/visits")
def visits():
    # State lives in Redis, not on the app container's disk.
    # INCR is atomic, so it also works with several app copies.
    count = store.incr("visits")
    return jsonify(visits=count, pod=os.environ.get("HOSTNAME", "local"))


if __name__ == "__main__":
    # Local development only; in the container gunicorn runs the app.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
