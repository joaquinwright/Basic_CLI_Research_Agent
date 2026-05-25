import html
import json
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request

import certifi

_BASE_API = "https://en.wikipedia.org/w/api.php"
_BASE_REST = "https://en.wikipedia.org/api/rest_v1"

# certifi provides the Mozilla CA bundle; required on macOS where Python's ssl
# doesn't use the system keychain. The context is created once and reused.
_SSL_CTX = ssl.create_default_context(cafile=certifi.where())
_HEADERS = {"User-Agent": "research-agent/0.1.0 (learning project)"}


def _get(url: str, params: dict | None = None) -> dict:
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers=_HEADERS)
    with urllib.request.urlopen(req, context=_SSL_CTX) as resp:
        return json.loads(resp.read())


def _strip_html(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def wikipedia_search(query: str) -> str:
    data = _get(_BASE_API, {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
        "srlimit": 5,
    })
    results = data["query"]["search"]
    if not results:
        return "No Wikipedia results found."
    lines = [f"- {r['title']}: {_strip_html(r['snippet'])}" for r in results]
    return "\n".join(lines)


def wikipedia_get_article(title: str) -> str:
    try:
        data = _get(f"{_BASE_REST}/page/summary/{urllib.parse.quote(title)}")
        return data.get("extract", "No extract available.")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return f"No Wikipedia article found for '{title}'."
        raise


SCHEMAS: list[dict] = [
    {
        "name": "wikipedia_search",
        "description": (
            "Search Wikipedia for articles matching a query. "
            "Use this when you need to find which Wikipedia article covers a topic. "
            "Returns up to 5 article titles with brief snippets."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query, e.g. 'Eiffel Tower history'",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "wikipedia_get_article",
        "description": (
            "Fetch the summary of a specific Wikipedia article by its exact title. "
            "Use this after wikipedia_search to get detailed content about an article. "
            "Returns the article's introductory extract (several paragraphs)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "The exact Wikipedia article title, e.g. 'Eiffel Tower'",
                }
            },
            "required": ["title"],
        },
    },
]

FUNCTIONS = {
    "wikipedia_search": wikipedia_search,
    "wikipedia_get_article": wikipedia_get_article,
}
