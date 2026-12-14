
from ddgs import DDGS


def search_web(query: str, max_results: int = 5) -> list:
    """Search the web using DuckDuckGo."""

    try:
        results = DDGS().text(
            query,
            max_results=max_results
        )

        search_results = []

        for result in results:
            search_results.append({
                "title": result.get("title", ""),
                "body": result.get("body", ""),
                "url": result.get("href", "")
            })

        if not search_results:
            return []

        return search_results

    except Exception as error:
        return [{"error": str(error)}]
