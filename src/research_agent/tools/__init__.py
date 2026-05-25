from typing import Callable

from research_agent.tools import wikipedia

# Passed verbatim to messages.create(tools=...) — the model reads these to decide
# which tool to call and with what arguments.
TOOL_SCHEMAS: list[dict] = [
    *wikipedia.SCHEMAS,
    # Phase 3: *web.SCHEMAS,
]

# Maps tool name → Python function. Built from each tool module's FUNCTIONS dict.
TOOL_FUNCTIONS: dict[str, Callable[..., str]] = {
    **wikipedia.FUNCTIONS,
    # Phase 3: **web.FUNCTIONS,
}


def dispatch(name: str, tool_input: dict) -> tuple[str, bool]:
    """Call a tool by name and return (result, is_error).

    Errors are returned as strings rather than raised so the agent loop can
    pass them back to the model as tool_result with is_error=True. The model
    can then try a different approach instead of crashing.
    """
    if name not in TOOL_FUNCTIONS:
        return f"Unknown tool: '{name}'", True
    try:
        return TOOL_FUNCTIONS[name](**tool_input), False
    except Exception as exc:
        return f"Tool error: {exc}", True
