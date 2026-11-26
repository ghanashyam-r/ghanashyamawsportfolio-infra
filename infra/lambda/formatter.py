import re


def _link_to_text(match):
    """
    Turn a Markdown link into plain text without losing the address.
    [LinkedIn](https://...)            -> LinkedIn (https://...)
    [Email](mailto:a@b.com)            -> Email (a@b.com)
    [a@b.com](mailto:a@b.com)          -> a@b.com
    """
    label = match.group(1).strip()
    target = match.group(2).strip()

    if target.lower().startswith("mailto:"):
        target = target[len("mailto:"):]

    if label == target:
        return target

    return f"{label} ({target})"


def format_response(text: str) -> str:
    """
    Clean the LLM response for a better chat experience.
    """

    if not text:
        return text

    # Convert Markdown links to plain text, keeping the URL or email visible.
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        _link_to_text,
        text
    )

    # Remove Markdown bold (**text** -> text)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)

    # Remove Markdown italics (*text* -> text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)

    # Remove Markdown headings (# Heading -> Heading)
    text = re.sub(r"^#+\s*", "", text, flags=re.MULTILINE)

    # Collapse excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove trailing spaces
    text = "\n".join(
        line.rstrip()
        for line in text.splitlines()
    )

    return text.strip()