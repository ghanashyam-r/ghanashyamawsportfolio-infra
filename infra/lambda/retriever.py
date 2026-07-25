import boto3

from config import DOCS_BUCKET, DOCS_PREFIX

s3 = boto3.client("s3")


def retrieve_documents():

    response = s3.list_objects_v2(
        Bucket=DOCS_BUCKET,
        Prefix=DOCS_PREFIX
    )

    documents = []

    for obj in response.get("Contents", []):

        key = obj["Key"]

        if not key.endswith(".md"):
            continue

        file = s3.get_object(
            Bucket=DOCS_BUCKET,
            Key=key
        )

        documents.append(
            file["Body"].read().decode("utf-8")
        )

    return "\n\n".join(documents)