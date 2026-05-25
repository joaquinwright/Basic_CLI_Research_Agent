import sys

import anthropic

from research_agent import config, tools

SYSTEM_PROMPT = """\
You are a precise research assistant. Follow these rules strictly:

1. TOOL SELECTION
   - For factual, encyclopedic, or biographical questions: use wikipedia_search then wikipedia_get_article.
   - For questions that include a specific URL, or where Wikipedia clearly won't have the answer \
(breaking news, niche technical docs, company sites): use fetch_url.
   - For conceptual, definitional, or general programming questions: answer from your own knowledge. \
Do not call a tool unless it would meaningfully improve the answer.

2. TOOL SEQUENCE
   - Always call wikipedia_search before wikipedia_get_article — never guess an article title.
   - Fetch only the URLs you actually need; do not speculatively browse.

3. ANSWER FORMAT
   - Be concise and direct. Lead with the answer, not with how you found it.
   - Cite sources inline (article title or URL) only when you used a tool to retrieve the information.
   - Do not describe your reasoning process or which tools you called.\
"""


def run(question: str, model: str | None = None, verbose: bool = True) -> str:
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    messages: list[dict] = [{"role": "user", "content": question}]

    for _step in range(config.MAX_STEPS):
        response = client.messages.create(
            model=model or config.MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=tools.TOOL_SCHEMAS,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    return block.text
            return ""

        if response.stop_reason == "tool_use":
            # Append the assistant's reply (tool_use blocks) to the conversation.
            messages.append({"role": "assistant", "content": response.content})

            # Execute every tool the model requested in this step, collect results.
            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                if verbose:
                    print(f"\n[tool_use]    {block.name}({block.input})", file=sys.stderr)
                result, is_error = tools.dispatch(block.name, block.input)
                if verbose:
                    preview = result[:300].replace("\n", " ")
                    suffix = "..." if len(result) > 300 else ""
                    print(f"[tool_result] {preview}{suffix}", file=sys.stderr)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                    "is_error": is_error,
                })

            # Tool results go back as a "user" turn — the model alternates roles,
            # and from its perspective your results are the next user input.
            messages.append({"role": "user", "content": tool_results})

        else:
            return f"[Stopped: unexpected stop_reason '{response.stop_reason}']"

    return f"[Stopped after {config.MAX_STEPS} steps without a final answer]"
