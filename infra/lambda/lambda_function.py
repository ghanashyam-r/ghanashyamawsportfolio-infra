import json
import logging

from bedrock_service import generate_response
from validation import validate_message
from config import CONTENT_TYPE

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def get_request_body(event):
    if "body" in event:
        return json.loads(event["body"])
    return event


def lambda_handler(event, context):

    try:

        logger.info(f"Received event: {event}")

        body = get_request_body(event)

        user_message = body.get("message", "")

        logger.info(f"User message: {user_message}")

        valid, error = validate_message(user_message)

        if not valid:
            return {
                "statusCode": 400,
                "headers": {
                    "Content-Type": CONTENT_TYPE
                },
                "body": json.dumps({
                    "error": error
                })
            }

        assistant_text = generate_response(user_message)

        logger.info("Bedrock response received successfully")

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": CONTENT_TYPE
            },
            "body": json.dumps({
                "response": assistant_text
            })
        }

    except Exception as e:

        logger.exception("Error invoking Bedrock")

        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": CONTENT_TYPE
            },
            "body": json.dumps({
                "error": str(e)
            })
        }