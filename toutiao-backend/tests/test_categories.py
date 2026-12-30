import json
import os

import pytest
from redis import Redis


@pytest.mark.skipif(os.getenv("RUN_INTEGRATION") != "1", reason="requires compose.test.yaml")
def test_categories_populate_cache(client):
    assert os.environ["DB_HOST"] == "mysql-test"
    assert os.environ["REDIS_HOST"] == "redis-test"
    key = "news:categories"
    with Redis(host="redis-test", decode_responses=True, socket_timeout=5) as cache:
        cache.delete(key)
        try:
            response = client.get("/api/news/categories")
            assert response.status_code == 200
            body = response.json()
            assert body["code"] == 200
            categories = body["data"]
            assert [item["name"] for item in categories] == [
                "头条", "社会", "国内", "国际", "娱乐", "体育", "科技", "财经"
            ]
            assert cache.ttl(key) > 0
            assert json.loads(cache.get(key)) == categories
        finally:
            cache.delete(key)
