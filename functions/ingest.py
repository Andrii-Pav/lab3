import json
import os

import boto3

from common import check_api_key, parse_time, response

sqs = boto3.client("sqs")
QUEUE_URL = os.environ["QUEUE_URL"]
API_KEY = os.environ["API_KEY"]
SENSOR_TYPES = ["temperature", "humidity", "light"]


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate(message):
    if not isinstance(message, dict):
        return "body must be a JSON object"
    for field in ["sensor_id", "sensor_type", "value", "unit", "location", "measured_at"]:
        if field not in message:
            return f"missing field: {field}"
    if not isinstance(message["sensor_id"], str) or not message["sensor_id"]:
        return "sensor_id must be a non-empty string"
    if message["sensor_type"] not in SENSOR_TYPES:
        return f"sensor_type must be one of {SENSOR_TYPES}"
    if not is_number(message["value"]):
        return "value must be a number"
    if not isinstance(message["unit"], str):
        return "unit must be a string"
    location = message["location"]
    if not isinstance(location, dict) or not is_number(location.get("lat")) or not is_number(location.get("lon")):
        return "location must be an object with numeric lat and lon"
    try:
        parse_time(message["measured_at"])
    except (TypeError, ValueError):
        return "measured_at must be ISO 8601 time in UTC"
    return None


def handler(event, context):
    if not check_api_key(event, API_KEY):
        return response(401, {"error": "invalid x-api-key"})
    try:
        message = json.loads(event.get("body") or "")
    except json.JSONDecodeError:
        return response(400, {"error": "body is not valid JSON"})
    error = validate(message)
    if error:
        return response(400, {"error": error})
    result = sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps(message))
    return response(202, {"message_id": result["MessageId"]})
