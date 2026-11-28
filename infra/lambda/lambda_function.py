import base64
import json
import logging
import re
import time
import uuid

from knowledge_base import retrieve_context
from prompt_builder import build_prompt
from bedrock_service import generate_response
from formatter import format_response
from validation import validate_message
from config import CONTENT_TYPE, NOT_FOUND_PHRASE
from storage import (
    get_visitor_hash,
    record_visitor,
    is_rate_limited,
    log_conversation,
)


logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Matches messages that are ONLY a greeting, e.g. "hi", "Hello!", "hey there",
# "good morning". A greeting followed by a question is NOT matched, so the
# question still gets a real answer.
GREETING_PATTERN = re.compile(
    r"^\s*(hi|hello|hey|hiya|good (morning|afternoon|evening))(\s+there)?[\s!.,?]*$",
    re.IGNORECASE,
)

GREETING_RESPONSE = (
    "Hello! Welcome to Ghanashyam's AI Portfolio. "
    "I can answer questions about Ghanashyam's professional experience, "
    "AWS projects, technical skills, certifications, education, and career journey. "
    "What would you like to know?"
)

NO_CONTEXT_RESPONSE = "I don't have information about that in Ghanashyam's portfolio."

RATE_LIMITED_RESPONSE = "You've sent a lot of messages. Please try again in a little while."

ERROR_RESPONSE = "Unable to process the request at this time."


class BadRequest(ValueError):
    """Raised when the request body is not usable JSON."""


def _response(status_code, payload):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": CONTENT_TYPE
        },
        "body": json.dumps(payload)
    }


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

    started = time.time()
    request_id = getattr(context, "aws_request_id", None) or str(uuid.uuid4())
    user_message = None

    def elapsed_ms():
        return int((time.time() - started) * 1000)

    try:

        logger.info("Received chatbot request")

        try:
            body = get_request_body(event)
        except BadRequest as error:
            return _response(400, {"error": str(error)})

        user_message = body.get("message", "")

        logger.info("User message received")

        valid, error = validate_message(user_message)

        if not valid:
            user_message = None
            return _response(400, {"error": error})

        # Daily unique visitors (greetings count as a visit).
        visitor_hash = get_visitor_hash(event)
        record_visitor(visitor_hash)

        if GREETING_PATTERN.match(user_message):
            return _response(200, {"response": GREETING_RESPONSE})

        # Only requests that reach the Knowledge Base and Bedrock count
        # toward the per-visitor limit.
        if is_rate_limited(visitor_hash):
            log_conversation(
                request_id, user_message, "rate_limited",
                details={"latency_ms": elapsed_ms()}
            )
            return _response(429, {"error": RATE_LIMITED_RESPONSE})

        portfolio_context, retrieval_info = retrieve_context(user_message)

        if not portfolio_context:

            logger.warning(
                "Knowledge Base returned no relevant context"
            )

            log_conversation(
                request_id, user_message, "no_context",
                answer=NO_CONTEXT_RESPONSE,
                details={**retrieval_info, "latency_ms": elapsed_ms()}
            )

            return _response(200, {"response": NO_CONTEXT_RESPONSE})

        prompt = build_prompt(
            portfolio_context=portfolio_context,
            user_message=user_message
        )

        assistant_text, generation_info = generate_response(prompt)
        assistant_text = format_response(assistant_text)

        logger.info(
            "Portfolio response generated successfully"
        )

        # The model may use a curly apostrophe, so compare loosely.
        normalised = assistant_text.replace("’", "'").lower()
        outcome = "not_found" if NOT_FOUND_PHRASE.lower() in normalised else "answered"

        log_conversation(
            request_id, user_message, outcome,
            answer=assistant_text,
            details={
                **retrieval_info,
                **generation_info,
                "latency_ms": elapsed_ms(),
            }
        )

        return _response(200, {"response": assistant_text})

    except Exception:

        logger.exception(
            "Error processing chatbot request"
        )

        log_conversation(
            request_id, user_message, "error",
            details={"latency_ms": elapsed_ms()}
        )

        return _response(500, {"error": ERROR_RESPONSE})
