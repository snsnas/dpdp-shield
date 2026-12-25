FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv/dpdp-shield
COPY pyproject.toml README.md ./
COPY app ./app
COPY sdk ./sdk
RUN pip install --no-cache-dir .
RUN useradd --create-home --uid 10001 shield
USER shield
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live')" || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
