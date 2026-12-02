import json
from datetime import datetime
from decimal import Decimal


def to_json(value):
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f"cannot serialize {type(value)}")


def response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, default=to_json),
    }


def check_api_key(event, api_key):
    headers = event.get("headers") or {}
    return headers.get("x-api-key") == api_key


def parse_time(text):
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None or moment.utcoffset().total_seconds() != 0:
        raise ValueError("time must be in UTC, for example 2026-12-02T13:00:00Z")
    return moment
