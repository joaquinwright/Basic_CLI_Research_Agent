import httpx
import trafilatura


def fetch_url(url: str) -> str:
    try:
        response = httpx.get(url, timeout=15, follow_redirects=True)
        response.raise_for_status()
    except httpx.TimeoutException:
        return f"Error: request to {url} timed out."
    except httpx.HTTPStatusError as exc:
        return f"Error: {url} returned HTTP {exc.response.status_code}."
    except httpx.RequestError as exc:
        return f"Error fetching {url}: {exc}"

    text = trafilatura.extract(response.text)
    if not text:
        return f"Error: could not extract article text from {url}."
    return text


SCHEMAS: list[dict] = [
    {
        "name": "fetch_url",
        "description": (
            "Fetch a web page and return its main article text, with boilerplate stripped. "
            "Use this when you have a specific URL to retrieve — news articles, documentation, "
            "blog posts, or any page not covered by Wikipedia. "
            "Do not use this for Wikipedia articles; use wikipedia_get_article instead."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The full URL to fetch, e.g. 'https://example.com/article'",
                }
            },
            "required": ["url"],
        },
    }
]

FUNCTIONS = {
    "fetch_url": fetch_url,
}
