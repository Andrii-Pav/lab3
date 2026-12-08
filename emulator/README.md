# Емулятор

Емулює три датчики: temp-1 (температура), hum-1 (вологість), light-1 (освітленість). Пише в журнал кількість надісланих повідомлень і помилок.

## Налаштування

- INGEST_URL — адреса приймача
- API_KEY — ключ доступу
- DURATION_SEC — тривалість роботи, за замовчуванням 300
- TEMP_INTERVAL_MS, HUM_INTERVAL_MS, LIGHT_INTERVAL_MS — інтервал надсилання, 20–100 мс

## Локальний запуск

```bash
pip install -r requirements.txt
python local_receiver.py
```

В іншому терміналі:

```bash
INGEST_URL=http://localhost:8080 API_KEY=test DURATION_SEC=15 python emulator.py
```

![Локальний запуск](../docs/img/emulator-local.png)

## Docker

```bash
docker build -t iot-emulator .
docker run --rm -e INGEST_URL=$INGEST_URL -e API_KEY=$API_KEY iot-emulator
```

Запуск у Docker з локальним приймачем:

![Docker](../docs/img/emulator-docker.png)

Запуск у Docker з AWS (5 хвилин):

![Docker з AWS](../docs/img/emulator-aws.png)
