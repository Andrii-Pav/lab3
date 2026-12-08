# Нереляційна база

## Реалізація

Таблиця DynamoDB lab3-iot-raw. Ключ розділу — sensor_id, ключ сортування — measured_at. Функція processor зберігає туди кожне повідомлення без змін.

Історія з DynamoDB:

```bash
curl -H "x-api-key: $API_KEY" "$API_URL/sensors/temp-1/history?limit=3&source=nosql"
```

![Історія з DynamoDB](img/history-nosql.png)

Повідомлення temp-broken, яке не вдалося обробити: у PostgreSQL його немає, у DynamoDB є.

![temp-broken у PostgreSQL і DynamoDB](img/temp-broken-sql-vs-nosql.png)

## Запит історії

PostgreSQL:

```sql
SELECT * FROM measurements
WHERE sensor_id = 'temp-1' AND measured_at BETWEEN '...' AND '...'
ORDER BY measured_at DESC LIMIT 100;
```

DynamoDB:

```python
table.query(
    KeyConditionExpression=Key("sensor_id").eq("temp-1") & Key("measured_at").between("...", "..."),
    ScanIndexForward=False,
    Limit=100,
)
```

## Порівняння

- Історія одного датчика — швидко в обох.
- Середнє значення по всіх датчиках — просто в PostgreSQL (AVG), в DynamoDB треба читати всю таблицю.
- Пошук аномалій за день — просто в PostgreSQL (WHERE), в DynamoDB потрібен додатковий індекс.
- JOIN з іншими таблицями — є в PostgreSQL, немає в DynamoDB.

## Масштабування запису

PostgreSQL працює на одному сервері, тому кількість записів обмежена його потужністю і кількістю з'єднань.

DynamoDB розподіляє дані за sensor_id. Що більше датчиків, то рівномірніше навантаження. Таблиця сама масштабується під кількість запитів.

## Висновок

Для потоку телеметрії краще DynamoDB: швидкий запис, немає проблеми з'єднань, запит історії точно відповідає ключам. PostgreSQL краще для аналітики і складних запитів.
