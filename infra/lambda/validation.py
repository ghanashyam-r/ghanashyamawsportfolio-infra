from config import MAX_PROMPT_LENGTH


def validate_message(message):
    if not isinstance(message, str):
        return False, "Message must be text."

    if not message.strip():
        return False, "Message cannot be empty."

    if len(message) > MAX_PROMPT_LENGTH:
        return False, f"Message exceeds {MAX_PROMPT_LENGTH} characters."

    return True, None