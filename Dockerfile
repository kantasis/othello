FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN --mount=type=secret,id=ca,target=/etc/ssl/certs/ca-certificates.crt pip install --no-cache-dir -r requirements.txt && mkdir instance && chown 10001:10001 instance
COPY --chmod=644 app.py .
COPY templates/ templates/
RUN chmod 755 templates && chmod 644 templates/page.html
USER 10001:10001
EXPOSE 8000
CMD ["gunicorn", "--bind=0.0.0.0:8000", "--workers=2", "app:create_app()"]
