# Черга недоставлених повідомлень

## Налаштування

Основна черга має DLQ. Після трьох невдалих спроб обробки повідомлення переходить у DLQ (maxReceiveCount = 3).

## Демонстрація

Надіслати неможливе значення:

```bash
curl -X POST "$INGEST_URL" -H "x-api-key: $API_KEY" -H "Content-Type: application/json" \
  -d '{"sensor_id":"temp-broken","sensor_type":"temperature","value":-300,"unit":"C","location":{"lat":49.84,"lon":24.03},"measured_at":"2026-12-02T15:00:00.000Z"}'
```

Через 3–4 хвилини перевірити DLQ:

```bash
aws sqs get-queue-attributes --queue-url "$DLQ_URL" --attribute-names ApproximateNumberOfMessages
```

Результат: у DLQ одне повідомлення, інші дані обробляються далі.

Помилка в журналі обробника:

![Помилка обробки](img/dlq-error-log.png)

Повідомлення в DLQ:

![Повідомлення в DLQ](img/dlq-message.png)

## Хто розбирає DLQ

DLQ перевіряє розробник. Якщо дані погані, повідомлення видаляють. Якщо була помилка в коді, її виправляють і повертають повідомлення в основну чергу.
