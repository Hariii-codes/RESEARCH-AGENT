from ddgs import DDGS
from typing import List
from graph.state import SearchResult

def tavily_search(query: str, max_results: int = 5) -> List[SearchResult]:
    """
    Perform web search using DuckDuckGo (free, no API key needed).

    Args:
        query: The search query string
        max_results: Maximum number of results to return (default: 5)

    Returns:
        List of SearchResult objects
    """
    try:
        ddgs = DDGS()
        results = ddgs.text(query, max_results=max_results)

        search_results = []
        for result in results:
            search_results.append(SearchResult(
                url=result.get("href", ""),
                title=result.get("title", ""),
                content=result.get("body", ""),
                sub_question=query
            ))

        return search_results

    except Exception as e:
        print(f"Search error for query '{query}': {str(e)}")
        return []
