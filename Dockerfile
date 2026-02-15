FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml pytest.ini ./
COPY api/ api/
COPY tests/ tests/

RUN pip install --no-cache-dir -e .

ENTRYPOINT ["pytest"]
