from langchain_tavily import TavilySearch

from schemas.news import NewsItem

MAX_RESULTS = 2


class NewsSearchError(Exception):
    """Raised when the Tavily news search fails (network error, invalid API key, quota exceeded, etc.)."""


tool = TavilySearch(
    max_results=MAX_RESULTS,
    topic="news",
    time_range="week",
)


async def search_flower_news(category: str = "flower industry news") -> list[NewsItem]:
    try:
        data = await tool.ainvoke({"query": category})
    except Exception as e:
        raise NewsSearchError("Tavily request failed") from e

    if not isinstance(data, dict) or "error" in data:
        raise NewsSearchError(f"Tavily returned an error: {data}")

    return [
        NewsItem(
            id=i,
            title=r.get("title", ""),
            url=r.get("url", ""),
            content=r.get("content", ""),
            published_date=r.get("published_date"),
        )
        for i , r in enumerate(data.get("results", [])[:MAX_RESULTS], start=1)
    ]
