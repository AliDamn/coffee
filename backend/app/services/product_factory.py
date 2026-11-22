"""Factory Method pattern — creating menu products.

Each product kind has different invariants: a drink must have a cup size, a bag of
beans a weight, a gift card a nominal in 500 ₸ steps. ``ProductCreator.create`` holds
the shared algorithm (common validation); subclasses override the *factory method*
``_make`` to build and validate their own kind. Adding a new kind = one new creator,
no ``if kind == ...`` chains in the API or the seeding code.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from app.core.errors import ValidationFailed
from app.db.models import Product, ProductKind


@dataclass(frozen=True)
class ProductSpec:
    category_id: int
    slug: str
    name: str
    name_kz: str
    price: int
    description: str = ""
    size_ml: int | None = None
    weight_g: int | None = None


class ProductCreator(ABC):
    kind: ClassVar[str]

    def create(self, spec: ProductSpec) -> Product:
        if spec.price <= 0:
            raise ValidationFailed("Цена должна быть больше нуля")
        if not spec.name.strip():
            raise ValidationFailed("Название не может быть пустым")
        product = self._make(spec)
        product.kind = self.kind
        product.is_available = True
        return product

    @abstractmethod
    def _make(self, spec: ProductSpec) -> Product:
        """Factory method: build a product of this creator's kind."""

    @staticmethod
    def _base(spec: ProductSpec, **extra: object) -> Product:
        return Product(
            category_id=spec.category_id,
            slug=spec.slug,
            name=spec.name.strip(),
            name_kz=spec.name_kz.strip(),
            description=spec.description.strip(),
            price=spec.price,
            **extra,
        )


class DrinkCreator(ProductCreator):
    kind = ProductKind.DRINK

    def _make(self, spec: ProductSpec) -> Product:
        if spec.size_ml is None or not 50 <= spec.size_ml <= 1000:
            raise ValidationFailed("Для напитка нужен объём 50–1000 мл")
        if spec.weight_g is not None:
            raise ValidationFailed("У напитка не может быть веса")
        return self._base(spec, size_ml=spec.size_ml, weight_g=None)


class FoodCreator(ProductCreator):
    kind = ProductKind.FOOD

    def _make(self, spec: ProductSpec) -> Product:
        if spec.size_ml is not None:
            raise ValidationFailed("У выпечки не может быть объёма")
        return self._base(spec, size_ml=None, weight_g=spec.weight_g)


class BeansCreator(ProductCreator):
    kind = ProductKind.BEANS

    def _make(self, spec: ProductSpec) -> Product:
        if spec.weight_g is None or not 100 <= spec.weight_g <= 5000:
            raise ValidationFailed("Для зерна нужен вес 100–5000 г")
        return self._base(spec, size_ml=None, weight_g=spec.weight_g)


class GiftCardCreator(ProductCreator):
    kind = ProductKind.GIFT

    def _make(self, spec: ProductSpec) -> Product:
        if spec.price % 500 or not 1000 <= spec.price <= 100_000:
            raise ValidationFailed("Номинал карты: 1 000–100 000 ₸, шаг 500 ₸")
        return self._base(spec, size_ml=None, weight_g=None)


_CREATORS: dict[str, ProductCreator] = {
    c.kind: c for c in (DrinkCreator(), FoodCreator(), BeansCreator(), GiftCardCreator())
}


def get_creator(kind: str) -> ProductCreator:
    try:
        return _CREATORS[kind]
    except KeyError:
        raise ValidationFailed(f"Неизвестный тип продукта: {kind}") from None
