import json
import os
from decimal import Decimal

import boto3

import db

table = boto3.resource("dynamodb").Table(os.environ["DYNAMO_TABLE"])


def process_temperature(message):
    value = message["value"]
    if value < -273.15:
        raise ValueError(f"temperature {value} C is below absolute zero")
    anomaly = value < -30 or value > 50
    return anomaly, {"fahrenheit": round(value * 9 / 5 + 32, 2)}


def process_humidity(message):
    value = message["value"]
    if value < 0 or value > 100:
        raise ValueError(f"humidity {value} % is outside 0..100")
    anomaly = value < 10 or value > 95
    return anomaly, {}


def process_light(message):
    value = message["value"]
    if value < 0:
        raise ValueError(f"light {value} lx is negative")
    previous = db.previous_value(message["sensor_id"], message["measured_at"])
    delta = None if previous is None else round(value - previous, 2)
    anomaly = delta is not None and abs(delta) > 500
    return anomaly, {"delta": delta}


PROCESSORS = {
    "temperature": process_temperature,
    "humidity": process_humidity,
    "light": process_light,
}


def process(body):
    message = json.loads(body)
    table.put_item(Item=json.loads(body, parse_float=Decimal))
    processor = PROCESSORS[message["sensor_type"]]
    anomaly, extra = processor(message)
    db.insert_measurement(message, anomaly, extra)
    print(f"saved {message['sensor_id']} {message['measured_at']} value={message['value']} anomaly={anomaly}")


def handler(event, context):
    failures = []
    for record in event["Records"]:
        try:
            process(record["body"])
        except Exception as error:
            print(f"ERROR message {record['messageId']}: {error}")
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}
