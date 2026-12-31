FROM python:3.12-slim AS test
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir pytest && pytest -q

FROM python:3.12-slim AS notif
WORKDIR /notification
COPY notification/notification.py .
ENV PORT=8080
EXPOSE 8080
ENTRYPOINT ["python", "notification.py"]
CMD ["serve"]

FROM python:3.12-slim
WORKDIR /app
COPY app.py .
EXPOSE 8001
CMD ["python", "app.py"]
