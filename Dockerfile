FROM ubuntu:latest
LABEL authors="fokcin01"

ENTRYPOINT ["top", "-b"]


FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /app

ENV UV_LINK_MODE=copy
ENV UV_NO_DEV=1
ENV PYTHONUNBUFFERED=1

COPY . .

RUN uv sync --frozen --no-dev

CMD ["uv", "run", "--no-sync", "python", "-m", "message_transfer.main"]
