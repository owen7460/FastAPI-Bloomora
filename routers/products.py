from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud import products
from dependencies.auth import get_current_user
from models.users import User
from schemas.products import ProductCreate, ProductUpdate
from services import products as product_service
from services.products import DuplicateSKUError

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("/{product_id:int}", status_code=status.HTTP_200_OK)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product_data = await products.get_product_by_id(db, product_id)
    if product_data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    return {
        "code": 200,
        "message": "get product successfully",
        "data": product_data,
    }


@router.get("/")
async def get_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100, alias="pageSize"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    skip = (page - 1) * page_size
    limit = page_size
    products_data = await products.get_products(db, skip, limit)
    return {
        "code": 200,
        "message": "get products successfully",
        "data": products_data,
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_product(
    product: ProductCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        product_data = await product_service.create_product(db, product)
    except DuplicateSKUError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    return {
        "code": 201,
        "message": "create product successfully",
        "data": product_data,
    }


@router.patch("/{product_id}")
async def update_product(
    product_id: int,
    product: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    updated_product = await products.update_product(db, product_id, product)

    if updated_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )

    return {
        "code": 200,
        "message": "update product successfully",
        "data": updated_product,
    }


@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted_product = await products.delete_product(db, product_id)

    if deleted_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )

    return {
        "code": 200,
        "message": "delete product successfully",
        "data": deleted_product,
    }


@router.get("/total")
async def get_total_stock_quantity(
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)
):
    data = await products.get_total_stock_quantity(db)
    return {
        "code": 200,
        "message": "get total stock quantity successfully",
        "data": data,
    }


@router.get("/stock-health-rate")
async def get_stock_health_rate(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = await products.get_stock_health_rate(db)

    return {
        "code": 200,
        "message": "get low stock rate successfully",
        "data": data,
    }


@router.get("/lowest-stock-items")
async def get_lowest_stock_items(
        limit: Annotated[int, Query( gt=0, lt=10, description="the number of item")]= 1,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user),
):
    data = await products.get_lowest_stock_items(db, limit)

    return {
        "code": 200,
        "message": "get lowest two stock items successfully",
        "data": data,
    }


@router.get("/inventory-value")
async def get_inventory_value(
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    data = await products.get_inventory_value(db)

    return {
        "code": 200,
        "message": "get inventory value successfully",
        "data": data,
    }