"""Strategy pattern — interchangeable pricing and loyalty algorithms.

* ``DiscountStrategy``: how a promo code changes the order price.
* ``StarEarningStrategy``: how many Жұлдыз stars an order earns
  (1 per 500 ₸; doubled on Wednesdays, as promised on the site's ribbon).

``OrderService`` and ``LoyaltyObserver`` depend only on the abstract interfaces, so a
new promo mechanic is a new class plus one registry line.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from datetime import datetime
from zoneinfo import ZoneInfo

from app.core.errors import ValidationFailed

ALMATY_TZ = ZoneInfo("Asia/Almaty")


class DiscountStrategy(ABC):
    code: str | None = None

    @abstractmethod
    def discount_for(self, subtotal: int) -> int:
        """Discount in tenge; never negative, never more than ``subtotal``."""


class NoDiscount(DiscountStrategy):
    def discount_for(self, subtotal: int) -> int:
        return 0


class PercentageDiscount(DiscountStrategy):
    def __init__(self, code: str, percent: int) -> None:
        if not 0 < percent < 100:
            raise ValueError("percent must be in (0, 100)")
        self.code, self.percent = code, percent

    def discount_for(self, subtotal: int) -> int:
        return subtotal * self.percent // 100


class FixedAmountDiscount(DiscountStrategy):
    def __init__(self, code: str, amount: int, min_subtotal: int) -> None:
        self.code, self.amount, self.min_subtotal = code, amount, min_subtotal

    def discount_for(self, subtotal: int) -> int:
        if subtotal < self.min_subtotal:
            raise ValidationFailed(
                f"Промокод {self.code} действует от {self.min_subtotal} ₸", code=self.code
            )
        return min(self.amount, subtotal)


PROMO_CODES: dict[str, DiscountStrategy] = {
    "DALA10": PercentageDiscount("DALA10", 10),
    "NAURYZ500": FixedAmountDiscount("NAURYZ500", 500, min_subtotal=3000),
}


def discount_strategy_for(code: str | None) -> DiscountStrategy:
    if not code:
        return NoDiscount()
    strategy = PROMO_CODES.get(code.strip().upper())
    if strategy is None:
        raise ValidationFailed("Промокод не найден или истёк")
    return strategy


class StarEarningStrategy(ABC):
    @abstractmethod
    def stars_for(self, total: int) -> int: ...


class StandardEarning(StarEarningStrategy):
    TENGE_PER_STAR = 500

    def stars_for(self, total: int) -> int:
        return max(total, 0) // self.TENGE_PER_STAR


class DoubleStarsWednesday(StarEarningStrategy):
    """Decorates another earning strategy: x2 on Wednesdays (Almaty time)."""

    def __init__(
        self,
        base: StarEarningStrategy | None = None,
        clock: Callable[[], datetime] = lambda: datetime.now(ALMATY_TZ),
    ) -> None:
        self.base = base or StandardEarning()
        self.clock = clock

    def stars_for(self, total: int) -> int:
        stars = self.base.stars_for(total)
        return stars * 2 if self.clock().weekday() == 2 else stars


def default_earning_strategy() -> StarEarningStrategy:
    return DoubleStarsWednesday(StandardEarning())
