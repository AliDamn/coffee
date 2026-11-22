"""Checkout and cancellation use cases.

Transaction boundaries live here: each public method is one unit of work and ends
with an explicit ``commit``. Any exception before that leaves the session dirty and
the request dependency rolls it back.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.errors import Conflict, NotFound, PaymentFailed, ValidationFailed
from app.db.models import Order, OrderItem, OrderStatus, Payment, PaymentStatus, User
from app.repositories.repositories import Repositories
from app.services.events import OrderEvent, OrderEventBus, OrderEventType
from app.services.payments.adapters import PaymentGateway, gateway_for
from app.services.pricing import discount_strategy_for

MAX_ITEMS_PER_ORDER = 99


@dataclass(frozen=True)
class CartLine:
    product_slug: str
    quantity: int


class OrderService:
    def __init__(
        self,
        session: Session,
        event_bus: OrderEventBus,
        gateway_resolver: Callable[[str], PaymentGateway] = gateway_for,
    ) -> None:
        self.session = session
        self.repos = Repositories(session)
        self.bus = event_bus
        self.resolve_gateway = gateway_resolver

    def place_order(
        self,
        user: User | None,
        lines: Iterable[CartLine],
        payment_method: str,
        promo_code: str | None = None,
    ) -> Order:
        quantities: dict[str, int] = {}
        for line in lines:
            quantities[line.product_slug] = quantities.get(line.product_slug, 0) + line.quantity
        if not quantities:
            raise ValidationFailed("Корзина пуста")
        if any(q > MAX_ITEMS_PER_ORDER for q in quantities.values()):
            raise ValidationFailed(f"Не больше {MAX_ITEMS_PER_ORDER} шт. одной позиции")

        products = self.repos.products.get_many_by_slugs(quantities)
        missing = sorted(set(quantities) - set(products))
        if missing:
            raise NotFound("Позиции нет в меню", slugs=missing)
        unavailable = sorted(s for s, p in products.items() if not p.is_available)
        if unavailable:
            raise Conflict("Позиция временно недоступна", slugs=unavailable)

        strategy = discount_strategy_for(promo_code)
        gateway = self.resolve_gateway(payment_method)

        subtotal = sum(products[s].price * q for s, q in quantities.items())
        discount = min(max(strategy.discount_for(subtotal), 0), subtotal)
        order = Order(
            user=user,
            status=OrderStatus.PENDING,
            subtotal=subtotal,
            discount=discount,
            total=subtotal - discount,
            promo_code=strategy.code,
            payment_method=gateway.provider,
            items=[
                OrderItem(product=products[s], quantity=q, unit_price=products[s].price)
                for s, q in quantities.items()
            ],
        )
        self.repos.orders.add(order)  # PENDING + id, still inside the transaction

        result = gateway.pay(f"DALA-{order.id}", order.total)
        order.payments.append(
            Payment(
                provider=gateway.provider,
                external_id=result.external_id,
                amount=order.total,
                status=PaymentStatus.SUCCEEDED if result.success else PaymentStatus.FAILED,
            )
        )
        if not result.success:
            order.status = OrderStatus.FAILED
            self.session.commit()  # keep the audit trail of the failed attempt
            raise PaymentFailed(result.message or "Платёж отклонён", order_id=order.id)

        order.status = OrderStatus.PAID
        self.bus.publish(OrderEvent(OrderEventType.PAID, order, self.session))
        self.session.commit()
        return order

    def cancel_order(self, user: User, order_id: int) -> Order:
        order = self.repos.orders.get_for_user(order_id, user.id)
        if order is None:
            raise NotFound("Заказ не найден")
        if order.status != OrderStatus.PAID:
            raise Conflict("Отменить можно только оплаченный заказ", status=order.status)
        payment = next((p for p in reversed(order.payments) if p.status == PaymentStatus.SUCCEEDED), None)
        if payment is None or payment.external_id is None:
            raise Conflict("Не найден платёж для возврата")

        result = self.resolve_gateway(order.payment_method).refund(payment.external_id)
        if not result.success:
            raise PaymentFailed(result.message or "Возврат не выполнен", order_id=order.id)

        payment.status = PaymentStatus.REFUNDED
        order.status = OrderStatus.CANCELLED
        self.bus.publish(OrderEvent(OrderEventType.CANCELLED, order, self.session))
        self.session.commit()
        return order
