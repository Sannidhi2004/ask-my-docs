FROM python:3.10-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 HF_HOME=/app/.cache/huggingface

# CPU-only PyTorch first: the default wheel pulls ~2 GB of CUDA libraries.
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY sources.yaml ./
COPY scripts ./scripts
COPY src ./src
COPY prompts ./prompts
COPY static ./static

# Build the corpus and vector index INTO the image so the container starts fast and needs no data volume.
# The SEC requires a contact in the User-Agent: docker build --build-arg SEC_USER_AGENT="Your Name you@example.com" .
ARG SEC_USER_AGENT
RUN SEC_USER_AGENT="$SEC_USER_AGENT" python scripts/download_data.py \
    && python -m src.chunk \
    && python -m src.index \
    && rm -rf data/raw

# The Gemini key is NOT in the image: pass it at run time (-e GEMINI_API_KEY=... or the host's secret settings).
ENV LLM_PROVIDER=gemini GEMINI_MODEL=gemini-3.5-flash-lite
EXPOSE 7860
CMD ["sh", "-c", "uvicorn src.api:app --host 0.0.0.0 --port ${PORT:-7860}"]
