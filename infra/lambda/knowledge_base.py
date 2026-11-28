import logging

import boto3

from config import KNOWLEDGE_BASE_ID


logger = logging.getLogger()

bedrock_agent = boto3.client(
    "bedrock-agent-runtime",
    region_name="us-east-1"
)


def retrieve_context(user_message):
    """
    Retrieve relevant portfolio information from the
    Amazon Bedrock Managed Knowledge Base.

    Returns (context_text, retrieval_info) where retrieval_info holds the
    chunk count, top score and source file names (no chunk text).
    """

    logger.info("Retrieving context from Bedrock Knowledge Base")

    response = bedrock_agent.retrieve(
        knowledgeBaseId=KNOWLEDGE_BASE_ID,

        retrievalQuery={
            "text": user_message
        },

        retrievalConfiguration={
            "managedSearchConfiguration": {
                "numberOfResults": 5
            }
        }
    )

    retrieval_results = response.get("retrievalResults", [])

    context_chunks = []
    scores = []
    sources = []

    for result in retrieval_results:

        text = result.get("content", {}).get("text")

        if text:
            context_chunks.append(text)

        scores.append(round(result.get("score", 0), 3))

        uri = result.get("location", {}).get("s3Location", {}).get("uri", "")
        sources.append(uri.rsplit("/", 1)[-1])

    # Log measurements only (scores and source file names), never chunk text.
    logger.info(
        "Retrieved %s Knowledge Base chunks; scores=%s; sources=%s",
        len(context_chunks),
        scores,
        sources
    )

    retrieval_info = {
        "chunks": len(context_chunks),
        "top_score": max(scores) if scores else None,
        "sources": sources,
    }

    return "\n\n".join(context_chunks), retrieval_info