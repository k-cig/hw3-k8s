from unittest import mock

import fakeredis
import redis

import app as app_module


def client():
    # Replace the real Redis with an in-memory fake for tests.
    app_module.store = fakeredis.FakeRedis(decode_responses=True)
    return app_module.app.test_client()


def test_health():
    res = client().get("/health")
    assert res.status_code == 200


def test_ready_when_redis_answers():
    assert client().get("/ready").status_code == 200


def test_not_ready_when_redis_is_down():
    c = client()
    with mock.patch.object(app_module.store, "ping", side_effect=redis.ConnectionError):
        assert c.get("/ready").status_code == 503


def test_visits_counts_up():
    c = client()
    assert c.get("/visits").get_json()["visits"] == 1
    assert c.get("/visits").get_json()["visits"] == 2
