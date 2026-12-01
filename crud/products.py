from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.products import Product
from schemas.products import ProductCreate, ProductUpdate


async def get_product_by_sku(db: AsyncSession, sku: str):
    stmt = select(Product).where(Product.sku == sku)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_product_by_id(db: AsyncSession, product_id: int) -> Product | None:
    return await db.get(Product, product_id)


async def get_products(db: AsyncSession, skip: int = 0, limit: int = 20):
    stmt = select(Product).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


async def create_product(db: AsyncSession, product: ProductCreate):
    product_obj = Product(**product.model_dump())
    db.add(product_obj)
    await db.flush()
    await db.refresh(product_obj)
    return product_obj


async def update_product(db: AsyncSession, product_id: int, product: ProductUpdate):
    product_obj = await get_product_by_id(db, product_id)

    if product_obj is None:
        return None

    update_data = product.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(product_obj, field, value)

    await db.flush()
    await db.refresh(product_obj)

    return product_obj


async def delete_product(db: AsyncSession, product_id: int):
    stmt = select(Product).where(Product.id == product_id)
    result = await db.execute(stmt)
    product_obj = result.scalar_one_or_none()

    if product_obj is None:
        return None

    await db.delete(product_obj)
    await db.flush()

    return product_obj


async def get_total_stock_quantity(db: AsyncSession):
    stmt = select(func.coalesce(func.sum(Product.stock_quantity), 0))
    return await db.scalar(stmt)


async def get_stock_health_rate(db: AsyncSession):
    stmt = select(
        func.count(Product.id),
        func.coalesce(
            func.sum(
                case(
                    (Product.stock_quantity <= Product.low_stock_threshold, 1), else_=0
                )
            ),
            0,
        ),
    ).where(Product.is_active == True)

    result = await db.execute(stmt)
    total_count, low_stock_count = result.one()

    return (total_count - low_stock_count) / total_count if total_count else 0.0


async def get_lowest_stock_items( db: AsyncSession, limit: int = 1):
    stmt = select(Product).order_by(Product.stock_quantity.asc()).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_inventory_value(db: AsyncSession):
    stmt = select(
        func.coalesce(
            func.sum(Product.cost_price * Product.stock_quantity), 0
        )
    )

    result = await db.execute(stmt)
    return result.scalars().one()