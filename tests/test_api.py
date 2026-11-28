from fastapi.testclient import TestClient

import src.api as api
from src.llm import LLMError


def fake_result(refused=False):
    return {
        "answer": "Net interest income was $95.4 billion [1].", "refused": refused, "retrieved": [],
        "sources": [{"number": 1, "chunk_id": "c1", "label": "JPM 10-K FY2025, Item 7, p. 47", "url": "https://example.com"}],
    }


def client(answer_fn):
    api.app.state.answer_fn = answer_fn
    api.app.state.limiter = api.RateLimiter(per_ip_per_minute=3, global_per_day=100)
    return TestClient(api.app)  # no `with`: skips the startup model loading


def test_ask_returns_answer_and_sources():
    response = client(lambda q, k: fake_result()).post("/ask", json={"question": "What was NII?"})
    assert response.status_code == 200
    body = response.json()
    assert body["answer"].startswith("Net interest income") and body["sources"][0]["number"] == 1 and "latency_ms" in body


def test_short_or_long_questions_are_rejected():
    c = client(lambda q, k: fake_result())
    assert c.post("/ask", json={"question": "hi"}).status_code == 422
    assert c.post("/ask", json={"question": "x" * 501}).status_code == 422


def test_llm_failure_becomes_503_without_leaking_details():
    def boom(q, k):
        raise LLMError("secret internal detail with key")

    response = client(boom).post("/ask", json={"question": "What was NII?"})
    assert response.status_code == 503 and "secret" not in response.text


def test_rate_limit_blocks_the_fourth_question_in_a_minute():
    c = client(lambda q, k: fake_result())
    codes = [c.post("/ask", json={"question": "What was NII?"}).status_code for _ in range(4)]
    assert codes == [200, 200, 200, 429]


def test_daily_global_limit():
    limiter = api.RateLimiter(per_ip_per_minute=100, global_per_day=2)
    assert limiter.check("a", now=0) is None and limiter.check("b", now=1) is None
    assert "daily" in limiter.check("c", now=2)
    assert limiter.check("c", now=90000) is None  # window slides after 24 h


def test_health_and_index_page():
    c = client(lambda q, k: fake_result())
    assert c.get("/health").json() == {"status": "ok"}
    assert "Ask My Docs" in c.get("/").text
