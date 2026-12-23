import json

from storage import remember


def ingest(path, tenant, message):
    event = json.loads(message)
    return remember(path, tenant, event["id"], event["body"])
