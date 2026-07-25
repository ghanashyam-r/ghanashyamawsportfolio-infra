import boto3

from config import (
    MODEL_ID,
    MAX_RESPONSE_TOKENS,
    TEMPERATURE
)

from prompts import SYSTEM_PROMPT

bedrock = boto3.client("bedrock-runtime")


def generate_response(user_message):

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
                        "text": user_message
                    }
                ]
            }
        ]
    )

    return response["output"]["message"]["content"][0]["text"]