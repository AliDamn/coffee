"""Unit tests for the five GoF patterns."""
import threading
from datetime import datetime
from decimal import Decimal

import pytest

from app.core.errors import ValidationFailed
from app.db.database import Database
from app.db.models import Notification, Order, ProductKind, User
from app.services.events import (
    LoyaltyObserver,
    NotificationObserver,
    OrderEvent,
    OrderEventBus,
    OrderEventType,
    OrderObserver,
    build_event_bus,
)
from app.services.payments.adapters import (
    CardAcquirerAdapter,
    KaspiQRAdapter,
    gateway_for,
)
from app.services.payments.providers import CardDeclined
from app.services.pricing import (
    DoubleStarsWednesday,
    FixedAmountDiscount,
    NoDiscount,
    PercentageDiscount,
    StandardEarning,
    discount_strategy_for,
)
from app.services.product_factory import (
    BeansCreator,
    DrinkCreator,
    FoodCreator,
    GiftCardCreator,
    ProductSpec,
    get_creator,
)


# ---------- Singleton ----------
class TestSingleton:
    def test_same_instance(self, database):
        assert Database() is Database() is Database.instance() is database

    def test_thread_safe_creation(self):
        Database.reset()
        seen = []
        threads = [threading.Thread(target=lambda: seen.append(Database("sqlite://"))) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert len({id(x) for x in seen}) == 1
        Database.reset()

    def test_second_url_is_ignored(self, database):
        assert Database("sqlite:///other.db").url == "sqlite://"

    def test_session_scope_rolls_back_on_error(self, database):
        with pytest.raises(RuntimeError):
            with database.session_scope() as s:
                s.add(User(email="x@mail.kz", password_hash="h", full_name="X", stars=0))
                s.flush()
                raise RuntimeError("boom")
        with database.session_scope() as s:
            assert s.query(User).filter_by(email="x@mail.kz").first() is None


# ---------- Factory Method ----------
def spec(**kw):
    base = dict(category_id=1, slug="test-item", name="Тест", name_kz="Тест", price=1000)
    base.update(kw)
    return ProductSpec(**base)


class TestFactoryMethod:
    @pytest.mark.parametrize(
        "kind,creator,extra",
        [
            ("drink", DrinkCreator, {"size_ml": 300}),
            ("food", FoodCreator, {}),
            ("beans", BeansCreator, {"weight_g": 250}),
            ("gift", GiftCardCreator, {"price": 5000}),
        ],
    )
    def test_registry_returns_matching_creator(self, kind, creator, extra):
        c = get_creator(kind)
        assert isinstance(c, creator)
        product = c.create(spec(**extra))
        assert product.kind == kind and product.is_available

    def test_drink_requires_size(self):
        with pytest.raises(ValidationFailed):
            DrinkCreator().create(spec())

    def test_beans_require_weight(self):
        with pytest.raises(ValidationFailed):
            BeansCreator().create(spec(weight_g=10))

    def test_food_cannot_have_volume(self):
        with pytest.raises(ValidationFailed):
            FoodCreator().create(spec(size_ml=200))

    def test_gift_nominal_step(self):
        with pytest.raises(ValidationFailed):
            GiftCardCreator().create(spec(price=5100))

    def test_common_validation(self):
        with pytest.raises(ValidationFailed):
            FoodCreator().create(spec(price=0))
        with pytest.raises(ValidationFailed):
            FoodCreator().create(spec(name="   "))

    def test_unknown_kind(self):
        with pytest.raises(ValidationFailed):
            get_creator("hookah")

    def test_drink_name_is_stripped(self):
        assert DrinkCreator().create(spec(name="  Латте ", size_ml=300)).name == "Латте"
        assert ProductKind.DRINK == "drink"


# ---------- Adapter ----------
class SpyKaspi:
    def __init__(self, response):
        self.response, self.calls = response, []

    def create_payment(self, merchant_order, amount_tiyn):
        self.calls.append((merchant_order, amount_tiyn))
        return self.response

    def reverse_payment(self, txn_id):
        return {"status": "REVERSED"} if txn_id == "KQR-1" else {"status": "ERROR"}


class SpyCard:
    def __init__(self, fail=False):
        self.fail, self.calls = fail, []

    def charge(self, amount, currency, reference):
        self.calls.append((amount, currency, reference))
        if self.fail:
            raise CardDeclined("AMOUNT_OVER_LIMIT")
        return "ch_1"

    def refund(self, charge_id):
        return charge_id == "ch_1"


class TestAdapter:
    def test_kaspi_converts_tenge_to_tiyn(self):
        client = SpyKaspi({"status": "APPROVED", "txn_id": "KQR-1"})
        result = KaspiQRAdapter(client).pay("DALA-1", 1850)
        assert client.calls == [("DALA-1", 185_000)]
        assert result.success and result.external_id == "KQR-1"

    def test_kaspi_decline_translated(self):
        result = KaspiQRAdapter(SpyKaspi({"status": "DECLINED", "reason": "LIMIT_EXCEEDED"})).pay("DALA-1", 10)
        assert not result.success and "лимит" in result.message

    def test_kaspi_refund(self):
        adapter = KaspiQRAdapter(SpyKaspi({}))
        assert adapter.refund("KQR-1").success
        assert not adapter.refund("bad").success

    def test_card_uses_decimal_and_currency(self):
        client = SpyCard()
        result = CardAcquirerAdapter(client).pay("DALA-2", 990)
        assert client.calls == [(Decimal(990), "KZT", "DALA-2")]
        assert result.success

    def test_card_exception_becomes_result(self):
        result = CardAcquirerAdapter(SpyCard(fail=True)).pay("DALA-3", 1)
        assert not result.success and "AMOUNT_OVER_LIMIT" in result.message

    def test_real_simulated_providers(self):
        assert gateway_for("kaspi").pay("DALA-4", 1000).success
        assert not gateway_for("kaspi").pay("DALA-4", 600_000).success
        assert not gateway_for("card").pay("DALA-5", 400_000).success
        charge = gateway_for("card").pay("DALA-6", 1000)
        assert gateway_for("card").refund(charge.external_id).success

    def test_unknown_method(self):
        with pytest.raises(ValidationFailed):
            gateway_for("crypto")


# ---------- Observer ----------
class Recorder(OrderObserver):
    def __init__(self):
        self.events = []

    def update(self, event):
        self.events.append(event.type)


class TestObserver:
    def test_tc01_two_observers_notified(self, session):
        """TC-01: subscribe two observers and trigger an event — both are notified."""
        bus, a, b = OrderEventBus(), Recorder(), Recorder()
        bus.subscribe(OrderEventType.PAID, a)
        bus.subscribe(OrderEventType.PAID, b)
        bus.publish(OrderEvent(OrderEventType.PAID, Order(id=1, total=0), session))
        assert a.events == b.events == [OrderEventType.PAID]

    def test_unsubscribe_and_no_duplicates(self, session):
        bus, a = OrderEventBus(), Recorder()
        bus.subscribe(OrderEventType.PAID, a)
        bus.subscribe(OrderEventType.PAID, a)
        bus.publish(OrderEvent(OrderEventType.PAID, Order(id=1, total=0), session))
        bus.unsubscribe(OrderEventType.PAID, a)
        bus.publish(OrderEvent(OrderEventType.PAID, Order(id=1, total=0), session))
        assert a.events == [OrderEventType.PAID]

    def test_only_matching_event_type(self, session):
        bus, a = OrderEventBus(), Recorder()
        bus.subscribe(OrderEventType.CANCELLED, a)
        bus.publish(OrderEvent(OrderEventType.PAID, Order(id=1, total=0), session))
        assert a.events == []

    def test_loyalty_and_notification(self, session):
        user = User(email="o@mail.kz", password_hash="h", full_name="O", stars=10)
        session.add(user)
        session.flush()
        order = Order(id=None, user=user, total=2600, subtotal=2600, discount=0,
                      payment_method="kaspi", status="PAID")
        session.add(order)
        session.flush()
        bus = OrderEventBus()
        bus.subscribe(OrderEventType.PAID, LoyaltyObserver(StandardEarning()))
        bus.subscribe(OrderEventType.PAID, NotificationObserver())
        bus.subscribe(OrderEventType.CANCELLED, LoyaltyObserver(StandardEarning()))
        bus.publish(OrderEvent(OrderEventType.PAID, order, session))
        assert order.stars_earned == 5 and user.stars == 15
        session.flush()  # sessions use autoflush=False
        assert session.query(Notification).filter_by(user_id=user.id).count() == 1
        bus.publish(OrderEvent(OrderEventType.CANCELLED, order, session))
        assert user.stars == 10

    def test_guest_order_ignored(self, session):
        bus = build_event_bus(StandardEarning())
        order = Order(id=7, user=None, total=5000)
        bus.publish(OrderEvent(OrderEventType.PAID, order, session))
        assert order.stars_earned in (None, 0)


# ---------- Strategy ----------
class TestStrategy:
    def test_no_code(self):
        assert isinstance(discount_strategy_for(None), NoDiscount)
        assert discount_strategy_for("").discount_for(1000) == 0

    def test_percentage(self):
        s = discount_strategy_for(" dala10 ")
        assert isinstance(s, PercentageDiscount) and s.discount_for(1850) == 185

    def test_fixed_requires_minimum(self):
        s = discount_strategy_for("NAURYZ500")
        assert isinstance(s, FixedAmountDiscount) and s.discount_for(3000) == 500
        with pytest.raises(ValidationFailed):
            s.discount_for(2999)

    def test_unknown_code(self):
        with pytest.raises(ValidationFailed):
            discount_strategy_for("FREECOFFEE")

    def test_invalid_percentage(self):
        with pytest.raises(ValueError):
            PercentageDiscount("X", 100)

    def test_earning_standard(self):
        assert StandardEarning().stars_for(1499) == 2
        assert StandardEarning().stars_for(-5) == 0

    @pytest.mark.parametrize("day,expected", [(datetime(2026, 11, 25), 6), (datetime(2026, 11, 24), 3)])
    def test_double_stars_on_wednesday(self, day, expected):
        assert DoubleStarsWednesday(clock=lambda: day).stars_for(1500) == expected
