# Build context is the repo root: docker build -f pipeline/Dockerfile .
FROM python:3.12-slim AS deps
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
COPY pipeline/requirements.txt pipeline/requirements.txt
RUN pip install --no-cache-dir -r pipeline/requirements.txt
# NLTK's VADER word list, as the base project's notebook 03 used. Pinned by hash: the download has no signature.
RUN python -m nltk.downloader -q -d /usr/local/share/nltk_data vader_lexicon \
 && echo "8adba4294eef3964d820bf655e37e61bdc3a341994356af59b74fb3b4a36ce5c  /usr/local/share/nltk_data/sentiment/vader_lexicon.zip" | sha256sum -c -

# The punctuator multiplies small matrices; extra OpenBLAS threads made s02 about 14 times slower.
# Torch (Stanza) has its own thread pool and is unaffected.
# MALLOC_ARENA_MAX: fewer glibc heaps, so freed parser memory can go back to the OS between chunks.
FROM deps AS dev
ENV OPENBLAS_NUM_THREADS=1 MALLOC_ARENA_MAX=2
RUN pip install --no-cache-dir pytest==9.2.0

FROM deps AS app
ARG GIT_COMMIT=unknown
ENV GIT_COMMIT=${GIT_COMMIT} ABSA_MODELS_DIR=/app/models OPENBLAS_NUM_THREADS=1 MALLOC_ARENA_MAX=2
COPY models/ models/
COPY pipeline/ pipeline/
ENTRYPOINT ["python", "-m", "pipeline"]
