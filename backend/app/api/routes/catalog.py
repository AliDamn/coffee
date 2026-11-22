from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.exc import IntegrityError

from app.api.deps import Repos, require_admin
from app.api.schemas import CategoryOut, ProductCreateIn, ProductOut, StoreOut
from app.core.errors import Conflict, NotFound, ValidationFailed
from app.services.product_factory import ProductSpec, get_creator

router = APIRouter(prefix="/api", tags=["catalog"])


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(repos: Repos):
    return repos.categories.list_all()


@router.get("/products", response_model=list[ProductOut])
def list_products(
    repos: Repos,
    category: Annotated[str | None, Query(pattern=r"^[a-z0-9-]{1,40}$")] = None,
    q: Annotated[str | None, Query(min_length=1, max_length=60)] = None,
    min_price: Annotated[int | None, Query(ge=0)] = None,
    max_price: Annotated[int | None, Query(ge=0)] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise ValidationFailed("min_price больше max_price")
    products = repos.products.search(
        category_slug=category, query=q, min_price=min_price, max_price=max_price,
        limit=limit, offset=offset,
    )
    return [ProductOut.from_product(p) for p in products]


@router.get("/products/{slug}", response_model=ProductOut)
def get_product(slug: str, repos: Repos):
    product = repos.products.get_by_slug(slug)
    if product is None:
        raise NotFound("Позиция не найдена")
    return ProductOut.from_product(product)


@router.post(
    "/admin/products",
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_product(body: ProductCreateIn, repos: Repos):
    category = repos.categories.get_by_slug(body.category_slug)
    if category is None:
        raise NotFound("Категория не найдена")
    product = get_creator(body.kind).create(
        ProductSpec(
            category_id=category.id, slug=body.slug, name=body.name, name_kz=body.name_kz,
            description=body.description, price=body.price,
            size_ml=body.size_ml, weight_g=body.weight_g,
        )
    )
    try:
        repos.products.add(product)
        repos.session.commit()
    except IntegrityError:
        repos.session.rollback()
        raise Conflict("Позиция с таким slug уже есть") from None
    product.category = category
    return ProductOut.from_product(product)


@router.get("/stores", response_model=list[StoreOut])
def list_stores(repos: Repos, city: Annotated[str | None, Query(max_length=60)] = None):
    return [StoreOut.from_store(s) for s in repos.stores.list_by_city(city)]
