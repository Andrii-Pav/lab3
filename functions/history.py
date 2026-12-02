import os
from datetime import timezone

import boto3
from boto3.dynamodb.conditions import Key

import db
from common import check_api_key, parse_time, response

table = boto3.resource("dynamodb").Table(os.environ["DYNAMO_TABLE"])
API_KEY = os.environ["API_KEY"]


def dynamo_format(moment):
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def read_dynamo(sensor_id, time_from, time_to, limit):
    result = table.query(
        KeyConditionExpression=Key("sensor_id").eq(sensor_id)
        & Key("measured_at").between(dynamo_format(time_from), dynamo_format(time_to)),
        ScanIndexForward=False,
        Limit=limit,
    )
    return result["Items"]


def handler(event, context):
    if not check_api_key(event, API_KEY):
        return response(401, {"error": "invalid x-api-key"})
    sensor_id = event["pathParameters"]["sensor_id"]
    params = event.get("queryStringParameters") or {}
    try:
        time_from = parse_time(params.get("from", "1970-01-01T00:00:00Z"))
        time_to = parse_time(params.get("to", "2100-01-01T00:00:00Z"))
        limit = int(params.get("limit", "100"))
    except ValueError as error:
        return response(400, {"error": str(error)})
    limit = min(max(limit, 1), 1000)
    source = params.get("source", "sql")
    if source == "nosql":
        items = read_dynamo(sensor_id, time_from, time_to, limit)
    else:
        items = db.history(sensor_id, time_from.isoformat(), time_to.isoformat(), limit)
    return response(200, items)
