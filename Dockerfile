# syntax=docker/dockerfile:1

# ---- build CSS ----
FROM debian:bookworm-slim AS css
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates && rm -rf /var/lib/apt/lists/*
ARG TAILWIND_VERSION=v4.3.5
ARG TARGETARCH
RUN case "$TARGETARCH" in arm64) A=arm64 ;; *) A=x64 ;; esac && \
    curl -sSL -o /usr/local/bin/tailwindcss \
      https://github.com/tailwindlabs/tailwindcss/releases/download/${TAILWIND_VERSION}/tailwindcss-linux-${A} && \
    chmod +x /usr/local/bin/tailwindcss
WORKDIR /src
COPY assets ./assets
COPY app/templates ./app/templates
RUN tailwindcss -i assets/input.css -o /out/styles.css --minify

# ---- app ----
FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV PYTHONUNBUFFERED=1 UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
WORKDIR /srv

# Install dependencies first so Docker can cache this layer.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY app ./app
COPY --from=css /out/styles.css ./app/static/css/styles.css

RUN useradd --create-home appuser
USER appuser
EXPOSE 8080
CMD [".venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--proxy-headers", "--forwarded-allow-ips", "*"]
