# Приймання даних

## Формат повідомлення

- sensor_id — рядок
- sensor_type — temperature, humidity або light
- value — число
- unit — рядок
- location — об'єкт з полями lat і lon
- measured_at — час в ISO 8601, UTC

Ключ передається в заголовку x-api-key.

## Приклад

```bash
curl -X POST "$INGEST_URL" \
  -H "Content-Type: application/json" \
  -H "x-api-key: $API_KEY" \
  -d '{"sensor_id":"temp-1","sensor_type":"temperature","value":21.7,"unit":"C","location":{"lat":49.84,"lon":24.03},"measured_at":"2026-12-02T13:00:00.000Z"}'
```

Відповіді:

- 202 — {"message_id": "..."}
- 400 — {"error": "опис помилки"}
- 401 — неправильний ключ

Перевірка (202, 400, 400, 401):

![Відповіді приймача](img/ingest-responses.png)

## Чому приймач не обробляє дані

Приймач тільки кладе дані в чергу, тому відповідає швидко. Черга зберігає повідомлення, якщо обробник зайнятий або впав. Обробник забирає дані пачками і не перевантажує базу.
