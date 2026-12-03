from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from dependencies.auth import get_current_user
from models import User
from services.flower_news import NewsSearchError, search_flower_news


router = APIRouter(
    prefix="/api/news",
    tags=["news"],
)


@router.get("/flowers")
async def get_flower_news(
    current_user: Annotated[User, Depends(get_current_user)],
    category: Annotated[str, Query(max_length=100)] = "flower industry news",
):
    try:
        items = await search_flower_news(category)
    except NewsSearchError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY, detail="news search failed"
        ) from e

    return {
        "code": 200,
        "message": "get news successfully",
        "data": items,
    }
