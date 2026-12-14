FROM python:3.11-slim
WORKDIR /app
COPY payment_webhook.py .
RUN pip install flask
EXPOSE 5000
CMD ["python3", "payment_webhook.py"]
