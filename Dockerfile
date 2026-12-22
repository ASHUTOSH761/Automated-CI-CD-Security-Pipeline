FROM python:3.12-slim
WORKDIR /app
COPY application/sample-app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY application/sample-app/ .
RUN useradd --create-home appuser
USER appuser
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
