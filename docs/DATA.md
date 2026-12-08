# Збереження і читання історії

## Таблиця

```sql
CREATE TABLE measurements (
    id BIGSERIAL PRIMARY KEY,
    sensor_id TEXT NOT NULL,
    sensor_type TEXT NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    unit TEXT NOT NULL,
    lat DOUBLE PRECISION NOT NULL,
    lon DOUBLE PRECISION NOT NULL,
    measured_at TIMESTAMPTZ NOT NULL,
    anomaly BOOLEAN NOT NULL DEFAULT FALSE,
    extra JSONB,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT measurements_sensor_time UNIQUE (sensor_id, measured_at)
);
```

Використано одну таблицю для всіх датчиків, бо в них однакові поля. Різні дані (°F, різниця значень) зберігаються в полі extra.

Унікальний ключ (sensor_id, measured_at) також є індексом. Він прискорює пошук за датчиком і часом.

## Запит історії

GET /sensors/{sensor_id}/history?from=...&to=...&limit=...

```bash
curl -H "x-api-key: $API_KEY" "$API_URL/sensors/temp-1/history?limit=2"
```

Відповідь (від нових до старих):

```json
[
  {"sensor_id": "temp-1", "sensor_type": "temperature", "value": 22.48, "unit": "C", "lat": 49.84, "lon": 24.03, "measured_at": "2026-12-02T14:21:52.286000+00:00", "anomaly": false, "extra": {"fahrenheit": 72.46}},
  {"sensor_id": "temp-1", "sensor_type": "temperature", "value": 22.4, "unit": "C", "lat": 49.84, "lon": 24.03, "measured_at": "2026-12-02T14:21:52.131000+00:00", "anomaly": false, "extra": {"fahrenheit": 72.32}}
]
```

Результат запитів історії для temp-1 і light-1:

![Історія з PostgreSQL](img/history-sql.png)

## Підключення до бази

Функції працюють у тій самій VPC, що й база. Адреса бази, користувач і пароль передаються через змінні середовища, які задає Terraform. З'єднання відкривається один раз і використовується повторно.

## Обмеження з'єднань

Кожна копія функції відкриває своє з'єднання до бази. При навантаженні Lambda запускає багато копій одночасно. PostgreSQL має ліміт з'єднань (для db.t4g.micro близько 80), і коли він вичерпується, нові підключення отримують помилку.

Що зроблено:
- не більше двох копій processor одночасно (maximum_concurrency = 2);
- повідомлення обробляються пачками по 10;
- з'єднання відкривається один раз і використовується повторно.

Інші рішення: RDS Proxy (пул з'єднань) або Aurora Serverless з Data API.
