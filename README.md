# Лабораторна робота 3. Обробка даних з IoT-сенсорів за допомогою serverless

Павлюк Андрій, група ІР-33.

## Архітектура

Емулятор надсилає дані датчиків на API Gateway. Функція ingest перевіряє запит і кладе його в чергу SQS. Функція processor забирає повідомлення з черги, обробляє і зберігає в PostgreSQL та DynamoDB. Повідомлення, які не вдалося обробити, потрапляють у чергу DLQ. Функція history повертає історію датчика.

Провайдер: AWS, регіон eu-central-1. Інфраструктура описана в Terraform.

## Адреса приймача

POST https://a0npdxpcyi.execute-api.eu-central-1.amazonaws.com/measurements

## Структура

- emulator/ — емулятор датчиків і Dockerfile
- functions/ — код Lambda-функцій
- terraform/ — інфраструктура
- docs/ — документація
- build.sh — пакує функції в zip
- env.sh — задає змінні для команд перевірки

## Запуск

```bash
./build.sh
terraform -chdir=terraform init
terraform -chdir=terraform apply
source env.sh
```

Емулятор:

```bash
cd emulator
python emulator.py
```

Видалення:

```bash
terraform -chdir=terraform destroy
```
