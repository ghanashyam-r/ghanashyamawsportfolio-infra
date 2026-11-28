"""
DynamoDB-backed features: per-visitor rate limiting, daily unique visitors
and conversation logging.

Every function here fails safe: a DynamoDB problem is logged as a warning and
never breaks the chat reply.

Item layout (one table, generic pk/sk, TTL on expires_at):
    RATE#<visitor hash>      | <hour, e.g. 2026-11-28T14>   -> count
    VISITORS#<day>           | <visitor hash>               -> marker
    LOG#<day>                | <timestamp>#<request id>     -> conversation log
"""

import hashlib
import hmac
import logging
import time
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError

from config import (
    TABLE_NAME,
    RATE_LIMIT_PER_HOUR,
    LOG_RETENTION_DAYS,
    VISITOR_HASH_SECRET,
)


logger = logging.getLogger()

dynamodb = boto3.client("dynamodb") if TABLE_NAME else None

RATE_ITEM_TTL_SECONDS = 2 * 60 * 60
DAY_SECONDS = 24 * 60 * 60


def _now():
    return datetime.now(timezone.utc)


def _expires_in(seconds):
    return {"N": str(int(time.time()) + seconds)}


def _is_conditional_failure(error):
    return error.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException"


def get_visitor_ip(event):
    """
    The visitor's IP. Behind CloudFront, API Gateway's sourceIp is a CloudFront
    server, so prefer the CloudFront-Viewer-Address header ("ip:port"), which
    CloudFront sets itself. Direct calls to API Gateway have no such header;
    there sourceIp is the real caller.
    """

    headers = event.get("headers") or {}
    viewer_address = headers.get("cloudfront-viewer-address")

    if viewer_address:
        # "203.0.113.10:4567" or "2001:db8::1:4567" -> drop the port.
        ip = viewer_address.rsplit(":", 1)[0].strip("[]")
        if ip:
            logger.info("Visitor IP source: cloudfront-viewer-address")
            return ip

    # Logs which source was used, never the IP itself.
    logger.info("Visitor IP source: sourceIp")

    return (
        event.get("requestContext", {})
        .get("http", {})
        .get("sourceIp")
    )


def get_visitor_hash(event):
    """
    A keyed hash of the visitor's IP that changes every day (UTC), so the raw
    IP is never stored and a visitor can't be followed across days.
    Returns None when the feature is off or no IP is available.
    """

    if not (TABLE_NAME and VISITOR_HASH_SECRET):
        return None

    ip = get_visitor_ip(event)

    if not ip:
        return None

    day = _now().strftime("%Y-%m-%d")

    return hmac.new(
        VISITOR_HASH_SECRET.encode("utf-8"),
        f"{day}|{ip}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()[:32]


def record_visitor(visitor_hash):
    """Write one marker per visitor per day (later writes are no-ops)."""

    if not (dynamodb and visitor_hash):
        return

    try:
        dynamodb.put_item(
            TableName=TABLE_NAME,
            Item={
                "pk": {"S": f"VISITORS#{_now().strftime('%Y-%m-%d')}"},
                "sk": {"S": visitor_hash},
                "expires_at": _expires_in(LOG_RETENTION_DAYS * DAY_SECONDS),
            },
            ConditionExpression="attribute_not_exists(pk)",
        )

    except ClientError as error:
        if not _is_conditional_failure(error):
            logger.warning("Visitor marker write failed: %s", error)

    except Exception as error:
        logger.warning("Visitor marker write failed: %s", error)


def is_rate_limited(visitor_hash):
    """
    Count this request in the visitor's current hour and report whether they
    are over the limit. One atomic conditional update, no separate read.
    Fails open: if DynamoDB is unavailable, the request is allowed.
    """

    if not (dynamodb and visitor_hash):
        return False

    try:
        dynamodb.update_item(
            TableName=TABLE_NAME,
            Key={
                "pk": {"S": f"RATE#{visitor_hash}"},
                "sk": {"S": _now().strftime("%Y-%m-%dT%H")},
            },
            UpdateExpression="ADD #count :one SET expires_at = if_not_exists(expires_at, :expires)",
            ConditionExpression="attribute_not_exists(#count) OR #count < :limit",
            ExpressionAttributeNames={"#count": "count"},
            ExpressionAttributeValues={
                ":one": {"N": "1"},
                ":limit": {"N": str(RATE_LIMIT_PER_HOUR)},
                ":expires": _expires_in(RATE_ITEM_TTL_SECONDS),
            },
        )
        return False

    except ClientError as error:
        if _is_conditional_failure(error):
            logger.info("Visitor is over the rate limit")
            return True

        logger.warning("Rate limit check failed, allowing request: %s", error)
        return False

    except Exception as error:
        logger.warning("Rate limit check failed, allowing request: %s", error)
        return False


def log_conversation(request_id, question, outcome, answer=None, details=None):
    """
    Store one conversation turn for later review (no visitor ID).
    outcome: answered | not_found | no_context | rate_limited | error
    details: optional dict of numbers/strings (scores, sources, tokens, latency).
    """

    if not dynamodb:
        return

    try:
        now = _now()

        item = {
            "pk": {"S": f"LOG#{now.strftime('%Y-%m-%d')}"},
            "sk": {"S": f"{now.strftime('%Y-%m-%dT%H:%M:%S.%fZ')}#{request_id}"},
            "outcome": {"S": outcome},
            "expires_at": _expires_in(LOG_RETENTION_DAYS * DAY_SECONDS),
        }

        if question:
            item["question"] = {"S": str(question)}

        if answer:
            item["answer"] = {"S": str(answer)}

        for key, value in (details or {}).items():
            if value is None or value == "" or value == []:
                continue
            if isinstance(value, bool):
                item[key] = {"BOOL": value}
            elif isinstance(value, (int, float)):
                item[key] = {"N": str(value)}
            elif isinstance(value, (list, tuple)):
                item[key] = {"S": ", ".join(str(v) for v in value)}
            else:
                item[key] = {"S": str(value)}

        dynamodb.put_item(TableName=TABLE_NAME, Item=item)

    except Exception as error:
        logger.warning("Conversation log write failed: %s", error)
