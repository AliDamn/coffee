"""Observer pattern — reacting to order lifecycle events.

``OrderEventBus`` (subject) publishes ``order.paid`` / ``order.cancelled``.
Observers are independent: loyalty stars, in-app notifications, audit log. The
order service does not know who listens, so new reactions (e.g. a push sender)
plug in without touching checkout code.
"""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import dataclass
from enum import Enum

from sqlalchemy.orm import Session

from app.db.models import Notification, Order
from app.repositories.repositories import UserRepository
from app.services.pricing import StarEarningStrategy, default_earning_strategy

logger = logging.getLogger("dala.orders")


class OrderEventType(str, Enum):
    PAID = "order.paid"
    CANCELLED = "order.cancelled"


@dataclass(frozen=True)
class OrderEvent:
    type: OrderEventType
    order: Order
    session: Session


class OrderObserver(ABC):
    @abstractmethod
    def update(self, event: OrderEvent) -> None: ...


class OrderEventBus:
    def __init__(self) -> None:
        self._observers: dict[OrderEventType, list[OrderObserver]] = defaultdict(list)

    def subscribe(self, event_type: OrderEventType, observer: OrderObserver) -> None:
        if observer not in self._observers[event_type]:
            self._observers[event_type].append(observer)

    def unsubscribe(self, event_type: OrderEventType, observer: OrderObserver) -> None:
        if observer in self._observers[event_type]:
            self._observers[event_type].remove(observer)

    def publish(self, event: OrderEvent) -> None:
        # Runs inside the caller's transaction: if an observer fails, the whole
        # checkout rolls back, so stars and order status can never diverge.
        for observer in list(self._observers[event.type]):
            observer.update(event)


class LoyaltyObserver(OrderObserver):
    def __init__(self, earning: StarEarningStrategy) -> None:
        self.earning = earning

    def update(self, event: OrderEvent) -> None:
        order = event.order
        if order.user is None:
            return
        users = UserRepository(event.session)
        if event.type is OrderEventType.PAID:
            order.stars_earned = self.earning.stars_for(order.total)
            if order.stars_earned:
                users.add_stars(order.user, order.stars_earned)
        elif event.type is OrderEventType.CANCELLED and order.stars_earned:
            users.remove_stars(order.user, order.stars_earned)


class NotificationObserver(OrderObserver):
    def update(self, event: OrderEvent) -> None:
        order = event.order
        if order.user is None:
            return
        if event.type is OrderEventType.PAID:
            text = f"Рахмет! Заказ №{order.id} оплачен: {order.total} ₸, +{order.stars_earned} жұлдыз."
        else:
            text = f"Заказ №{order.id} отменён, {order.total} ₸ вернутся на ваш счёт."
        event.session.add(Notification(user_id=order.user.id, order_id=order.id, message=text))


class AuditLogObserver(OrderObserver):
    def update(self, event: OrderEvent) -> None:
        logger.info("%s order_id=%s total=%s", event.type.value, event.order.id, event.order.total)


def build_event_bus(earning: StarEarningStrategy | None = None) -> OrderEventBus:
    bus = OrderEventBus()
    loyalty = LoyaltyObserver(earning or default_earning_strategy())
    notifications = NotificationObserver()
    audit = AuditLogObserver()
    for event_type in OrderEventType:
        # order matters: stars are computed before the notification text uses them
        bus.subscribe(event_type, loyalty)
        bus.subscribe(event_type, notifications)
        bus.subscribe(event_type, audit)
    return bus
