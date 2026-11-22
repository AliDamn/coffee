from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import CurrentUser, OptionalUser, Repos, get_order_service
from app.api.schemas import MessageOut, OrderCreateIn, OrderOut, SubscriptionIn
from app.core.errors import NotFound
from app.db.models import Subscription
from app.services.order_service import CartLine, OrderService

router = APIRouter(prefix="/api", tags=["orders"])
Service = Annotated[OrderService, Depends(get_order_service)]


@router.post("/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def place_order(body: OrderCreateIn, user: OptionalUser, service: Service, repos: Repos):
    order = service.place_order(
        user,
        [CartLine(i.product_slug, i.quantity) for i in body.items],
        payment_method=body.payment_method,
        promo_code=body.promo_code,
    )
    return OrderOut.from_order(repos.orders.get_with_items(order.id))


@router.get("/orders", response_model=list[OrderOut])
def my_orders(user: CurrentUser, repos: Repos):
    return [OrderOut.from_order(o) for o in repos.orders.list_for_user(user.id)]


@router.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: int, user: CurrentUser, repos: Repos):
    order = repos.orders.get_for_user(order_id, user.id)
    if order is None:
        raise NotFound("Заказ не найден")
    return OrderOut.from_order(order)


@router.post("/orders/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int, user: CurrentUser, service: Service, repos: Repos):
    order = service.cancel_order(user, order_id)
    return OrderOut.from_order(repos.orders.get_with_items(order.id))


@router.post("/subscriptions", response_model=MessageOut, status_code=status.HTTP_202_ACCEPTED)
def subscribe(body: SubscriptionIn, repos: Repos) -> MessageOut:
    # Same answer whether or not the address exists: no e-mail enumeration.
    if repos.subscriptions.get_by_email(body.email) is None:
        repos.subscriptions.add(Subscription(email=body.email.lower()))
        repos.session.commit()
    return MessageOut(status="subscribed")
