import logging
import boto3

from config import (
    MODEL_ID,
    MAX_RESPONSE_TOKENS,
    TEMPERATURE
)

from prompts import SYSTEM_PROMPT

logger = logging.getLogger()

bedrock = boto3.client("bedrock-runtime")


def generate_response(prompt):
    # Keep this exact text: the CloudWatch metric filter in monitoring.tf
    # counts it to drive the Bedrock usage alarm.
    logger.info("Invoking Bedrock")

    response = bedrock.converse(
        modelId=MODEL_ID,
        system=[
            {
                "text": SYSTEM_PROMPT
            }
        ],
        inferenceConfig={
            "maxTokens": MAX_RESPONSE_TOKENS,
            "temperature": TEMPERATURE
        },
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "text": prompt
                    }
                ]
            }
        ]
    )

    # Log measurements only, never the prompt or the answer text.
    usage = response.get("usage", {})

    logger.info(
        "Bedrock response: stop_reason=%s input_tokens=%s output_tokens=%s latency_ms=%s",
        response.get("stopReason"),
        usage.get("inputTokens"),
        usage.get("outputTokens"),
        response.get("metrics", {}).get("latencyMs")
    )

    generation_info = {
        "stop_reason": response.get("stopReason"),
        "input_tokens": usage.get("inputTokens"),
        "output_tokens": usage.get("outputTokens"),
        "bedrock_latency_ms": response.get("metrics", {}).get("latencyMs"),
    }

    # Returns (answer_text, generation_info).
    return response["output"]["message"]["content"][0]["text"], generation_info