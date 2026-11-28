import logging
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from src.answer import answer_question
from src.config import ROOT
from src.llm import LLMError

log = logging.getLogger("askmydocs")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

PER_IP_PER_MINUTE = 6
GLOBAL_PER_DAY = 300  # protects the free Gemini quota and any spending cap if the demo link is shared widely


class RateLimiter:
    """In-memory sliding-window limiter. Fine for one process; a real deployment would use Redis."""

    def __init__(self, per_ip_per_minute, global_per_day):
        self.per_ip_per_minute, self.global_per_day = per_ip_per_minute, global_per_day
        self.by_ip = defaultdict(deque)
        self.today = deque()

    def check(self, ip, now=None):
        """Return None if allowed (and record it), else a message saying which limit was hit."""
        now = time.time() if now is None else now
        window = self.by_ip[ip]
        while window and now - window[0] > 60:
            window.popleft()
        while self.today and now - self.today[0] > 86400:
            self.today.popleft()
        if len(window) >= self.per_ip_per_minute:
            return f"Rate limit: at most {self.per_ip_per_minute} questions per minute."
        if len(self.today) >= self.global_per_day:
            return "The demo has reached its daily question limit. Please try again tomorrow."
        window.append(now)
        self.today.append(now)
        return None


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@asynccontextmanager
async def lifespan(app):
    # Load the embedding model, Chroma and BM25 once at startup; the first request would otherwise take ~30 s.
    from src.bm25 import _index
    from src.embed import get_model
    from src.index import get_collection

    started = time.perf_counter()
    get_model()
    get_collection()
    _index()
    log.info("models and indexes loaded in %.1fs", time.perf_counter() - started)
    yield


app = FastAPI(title="Ask My Docs", lifespan=lifespan)
app.state.answer_fn = answer_question
app.state.limiter = RateLimiter(PER_IP_PER_MINUTE, GLOBAL_PER_DAY)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(body: AskRequest, request: Request):
    ip = request.client.host if request.client else "unknown"
    blocked = app.state.limiter.check(ip)
    if blocked:
        raise HTTPException(status_code=429, detail=blocked)
    started = time.perf_counter()
    try:
        result = app.state.answer_fn(body.question.strip(), k=6)
    except LLMError as error:
        log.error("llm failure: %s", error)
        raise HTTPException(status_code=503, detail="The language model is unavailable right now. Please try again shortly.")
    except Exception:
        log.exception("unexpected failure")
        raise HTTPException(status_code=500, detail="Something went wrong answering that question.")
    latency_ms = int((time.perf_counter() - started) * 1000)
    log.info("ask ms=%d refused=%s sources=%d q=%r", latency_ms, result["refused"], len(result["sources"]), body.question[:80])
    return {
        "answer": result["answer"],
        "refused": result["refused"],
        "sources": result["sources"],
        "latency_ms": latency_ms,
    }


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.exception_handler(Exception)
async def unhandled(request, exc):
    log.exception("unhandled error")
    return JSONResponse(status_code=500, content={"detail": "Internal error."})
