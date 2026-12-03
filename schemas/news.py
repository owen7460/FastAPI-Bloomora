from pydantic import BaseModel


class NewsItem(BaseModel):
    id: int
    title: str
    url: str
    content: str
    published_date: str | None = None
