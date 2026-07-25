def build_prompt(portfolio_context, user_message):

    return f"""
You are answering questions about Ghanashyam.

The text below is reference material only.

Never copy its headings or formatting.

Read it, understand it, and answer naturally as if speaking to a recruiter.

If the user asks for details, explain in paragraphs rather than repeating the document structure.

Reference Material:

{portfolio_context}

User Question:
{user_message}
"""