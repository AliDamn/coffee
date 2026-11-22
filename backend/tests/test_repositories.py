"""Repository (DAL) tests against the real schema.sql + seed.sql."""
from app.db.models import Notification, Order, OrderItem, Subscription, User
from app.repositories.repositories import Repositories


def test_tc02_save_and_reload(database):
    """TC-02: save a record and reload it in a new session — data matches."""
    with database.session_scope() as s:
        Repositories(s).users.add(User(email="Saule@Mail.kz", password_hash="h", full_name="Сәуле", stars=3))
    with database.session_scope() as s:
        loaded = Repositories(s).users.get_by_email("saule@mail.kz")
        assert (loaded.full_name, loaded.stars) == ("Сәуле", 3)
        assert Repositories(s).users.get(loaded.id).email == "Saule@Mail.kz"


def test_seed_loaded(session):
    repos = Repositories(session)
    assert len(repos.categories.list_all()) == 7
    assert repos.products.get_by_slug("baursak").category.slug == "bakery"
    assert repos.users.get_by_email("demo@dala.kz").stars == 120


def test_product_search_filters(session):
    repos = Repositories(session)
    cold = repos.products.search(category_slug="cold")
    assert {p.slug for p in cold} == {"cold-brew", "talkan-frappe", "oblepikha", "iced-latte"}
    cheap = repos.products.search(max_price=700)
    assert {p.slug for p in cheap} == {"baursak", "cookie"}
    assert [p.slug for p in repos.products.search(query="латте", category_slug="cold")] == ["iced-latte"]
    assert repos.products.search(min_price=10_000, max_price=10_000)[0].slug == "gift-altyn"


def test_search_escapes_like_wildcards(session):
    repos = Repositories(session)
    assert repos.products.search(query="%") == []
    assert repos.products.search(query="_") == []
    assert repos.products.search(query="' OR 1=1 --") == []


def test_unavailable_products_hidden(session):
    repos = Repositories(session)
    repos.products.get_by_slug("matcha").is_available = False
    session.flush()
    assert "matcha" not in {p.slug for p in repos.products.search()}
    assert "matcha" in {p.slug for p in repos.products.search(only_available=False)}


def test_get_many_by_slugs(session):
    found = Repositories(session).products.get_many_by_slugs(["espresso", "nope"])
    assert set(found) == {"espresso"}


def test_orders_isolated_per_user(session):
    repos = Repositories(session)
    a = repos.users.add(User(email="a@mail.kz", password_hash="h", full_name="A", stars=0))
    b = repos.users.add(User(email="b@mail.kz", password_hash="h", full_name="B", stars=0))
    espresso = repos.products.get_by_slug("espresso")
    order = repos.orders.add(Order(user=a, status="PAID", subtotal=750, discount=0, total=750,
                                   payment_method="kaspi",
                                   items=[OrderItem(product=espresso, quantity=1, unit_price=750)]))
    assert repos.orders.get_for_user(order.id, a.id).items[0].product.slug == "espresso"
    assert repos.orders.get_for_user(order.id, b.id) is None
    assert len(repos.orders.list_for_user(a.id)) == 1
    assert repos.orders.list_for_user(b.id) == []


def test_star_updates_never_negative(session):
    repos = Repositories(session)
    user = repos.users.add(User(email="s@mail.kz", password_hash="h", full_name="S", stars=5))
    repos.users.add_stars(user, 10)
    assert user.stars == 15
    repos.users.remove_stars(user, 100)
    assert user.stars == 0


def test_misc_repositories(session):
    repos = Repositories(session)
    user = repos.users.add(User(email="n@mail.kz", password_hash="h", full_name="N", stars=0))
    repos.notifications.add(Notification(user_id=user.id, message="hi"))
    assert [n.message for n in repos.notifications.list_for_user(user.id)] == ["hi"]
    repos.subscriptions.add(Subscription(email="news@mail.kz"))
    assert repos.subscriptions.get_by_email("NEWS@mail.kz") is not None
    assert {s.city for s in repos.stores.list_by_city("Астана")} == {"Астана"}
    assert len(repos.stores.list(limit=3)) == 3
    sub = repos.subscriptions.get_by_email("news@mail.kz")
    repos.subscriptions.delete(sub)
    assert repos.subscriptions.get_by_email("news@mail.kz") is None
