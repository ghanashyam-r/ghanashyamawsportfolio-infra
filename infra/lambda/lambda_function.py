import base64
import json
import logging
import re

from knowledge_base import retrieve_context
from prompt_builder import build_prompt
from bedrock_service import generate_response
from formatter import format_response
from validation import validate_message
from config import CONTENT_TYPE


logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Matches messages that are ONLY a greeting, e.g. "hi", "Hello!", "hey there",
# "good morning". A greeting followed by a question is NOT matched, so the
# question still gets a real answer.
GREETING_PATTERN = re.compile(
    r"^\s*(hi|hello|hey|hiya|good (morning|afternoon|evening))(\s+there)?[\s!.,?]*$",
    re.IGNORECASE,
)


class BadRequest(ValueError):
    """Raised when the request body is not usable JSON."""


def get_request_body(event):

    # Direct invoke (e.g. a console test event): the event is the body.
    if "body" not in event:
        return event

    raw = event.get("body")

    if raw is None:
        return {}

    try:
        # API Gateway base64-encodes some request bodies.
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw).decode("utf-8")

        body = json.loads(raw)

    except ValueError:
        raise BadRequest("Request body must be valid JSON.")

    if not isinstance(body, dict):
        raise BadRequest("Request body must be a JSON object.")

    return body


def lambda_handler(event, context):

    try:

        logger.info("Received chatbot request")

        try:
            body = get_request_body(event)
        except BadRequest as error:
            return {
                "statusCode": 400,
                "headers": {
                    "Content-Type": CONTENT_TYPE
                },
                "body": json.dumps({
                    "error": str(error)
                })
            }

        user_message = body.get("message", "")

        logger.info("User message received")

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
        
        
        if GREETING_PATTERN.match(user_message):

            return {
                "statusCode": 200,
                "headers": {
                    "Content-Type": CONTENT_TYPE
                },
                "body": json.dumps({
                    "response": (
                        "Hello! Welcome to Ghanashyam's AI Portfolio. "
                        "I can answer questions about Ghanashyam's professional experience, "
                        "AWS projects, technical skills, certifications, education, and career journey. "
                        "What would you like to know?"
                    )
                })
            }

        portfolio_context = retrieve_context(user_message)

        if not portfolio_context:

            logger.warning(
                "Knowledge Base returned no relevant context"
            )

            return {
                "statusCode": 200,
                "headers": {
                    "Content-Type": CONTENT_TYPE
                },
                "body": json.dumps({
                    "response":
                    "I don't have information about that in Ghanashyam's portfolio."
                })
            }

        prompt = build_prompt(
            portfolio_context=portfolio_context,
            user_message=user_message
        )

        assistant_text = generate_response(prompt)
        assistant_text = format_response(assistant_text)

        logger.info(
            "Portfolio response generated successfully"
        )

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": CONTENT_TYPE
            },
            "body": json.dumps({
                "response": assistant_text
            })
        }

    except Exception:

        logger.exception(
            "Error processing chatbot request"
        )

        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": CONTENT_TYPE
            },
            "body": json.dumps({
                "error":
                "Unable to process the request at this time."
            })
        }