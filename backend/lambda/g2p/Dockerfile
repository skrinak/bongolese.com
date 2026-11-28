FROM python:3.12-slim-trixie

RUN apt-get update \
    && apt-get install -y --no-install-recommends espeak-ng \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.12.10 /uv /usr/local/bin/uv

WORKDIR /var/task
COPY pyproject.toml uv.lock ./
RUN uv export --frozen --no-dev --no-emit-project --no-hashes -o /tmp/requirements.txt \
    && uv pip install --system --no-cache -r /tmp/requirements.txt awslambdaric==4.2.3 \
    && rm /tmp/requirements.txt

COPY g2p ./g2p
RUN python -W ignore -m compileall -q /usr/local/lib/python3.12/site-packages /var/task/g2p

ENV HOME=/tmp \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

ENTRYPOINT ["python", "-m", "awslambdaric"]
CMD ["g2p.handler.handler"]
