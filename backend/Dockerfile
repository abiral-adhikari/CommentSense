FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./backend/
COPY sentiment.py .
ENV MODEL_DIR=/models
USER 10001:10001
EXPOSE 5328
CMD ["gunicorn", "--bind", "0.0.0.0:5328", "--workers", "1", "--timeout", "180", "backend.app:app"]
