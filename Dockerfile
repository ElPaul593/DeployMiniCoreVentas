FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ARG APP_VERSION=v1
ARG SIMULATE_ERROR=false
ENV APP_VERSION=${APP_VERSION}
ENV SIMULATE_ERROR=${SIMULATE_ERROR}
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
