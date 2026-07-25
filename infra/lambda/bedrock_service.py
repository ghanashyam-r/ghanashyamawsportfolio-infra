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

    return response["output"]["message"]["content"][0]["text"]