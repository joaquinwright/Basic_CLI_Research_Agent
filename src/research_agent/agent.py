import sys

import anthropic

from research_agent import config, tools

SYSTEM_PROMPT = """\
You are a research assistant. \
Use the provided tools when the question requires current, specific, or verifiable information. \
Answer from your own knowledge when the question is general or conceptual. \
Cite sources (article titles or URLs) when you used a tool.\
"""


def run(question: str) -> str:
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    messages: list[dict] = [{"role": "user", "content": question}]

    for _step in range(config.MAX_STEPS):
        response = client.messages.create(
            model=config.MODEL,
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
                print(f"\n[tool_use]    {block.name}({block.input})", file=sys.stderr)
                result, is_error = tools.dispatch(block.name, block.input)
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
