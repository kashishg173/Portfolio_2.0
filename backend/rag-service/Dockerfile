FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
# Install CPU-only torch by itself first, with --no-deps. Confirmed via
# `pip install --dry-run`: PyTorch's index hosts its own copies of common
# packages (jinja2, sympy, networkx, filelock...), so even with
# --extra-index-url pip can resolve torch's dependencies from that slow,
# torch-only mirror instead of PyPI — that's what made earlier builds take
# 10-20+ minutes. --no-deps stops that: only the torch wheel itself comes
# from PyTorch's index, and the requirements.txt install below (plain PyPI)
# supplies torch's actual dependencies, already pinned there anyway.
# This also avoids the default (GPU/CUDA-enabled) torch build, which drags in
# ~2GB of unusable NVIDIA CUDA libraries for a container with no GPU.
RUN pip install --no-cache-dir --timeout 120 --retries 2 --no-deps \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    torch==2.14.1+cpu
RUN pip install --no-cache-dir --timeout 120 --retries 2 -r requirements.txt

# Bake the embedding model into the image so cold starts don't download
# ~90MB from Hugging Face (slow, and rate-limited for anonymous requests).
# Must match MODEL_NAME in app/services/embeddings.py.
# Unprivileged runtime user (code stays root-owned, read-only to the app).
RUN useradd --system --uid 10001 --no-create-home app \
    && mkdir -p /opt/hf-cache && chown app /opt/hf-cache
ENV HF_HOME=/opt/hf-cache
USER app
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
ENV HF_HUB_OFFLINE=1

COPY . .

EXPOSE 8080
CMD exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}
