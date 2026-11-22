"""Integration tests: HTTP API + services + real SQL schema."""
from tests.conftest import register

ADMIN = {"X-Admin-Key": "test-admin-key-123456"}


def order(client, items, headers=None, **extra):
    body = {"items": [{"product_slug": s, "quantity": q} for s, q in items], **extra}
    return client.post("/api/orders", json=body, headers=headers or {})


# ---------- system & catalog ----------
def test_health_and_security_headers(client):
    r = client.get("/api/health")
    assert r.json() == {"status": "ok"}
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert "default-src 'self'" in r.headers["content-security-policy"]
    assert r.headers["cache-control"] == "no-store"


def test_frontend_served(client):
    r = client.get("/")
    assert r.status_code == 200 and "DALA" in r.text


def test_categories_and_products(client):
    assert len(client.get("/api/categories").json()) == 7
    products = client.get("/api/products", params={"category": "tea"}).json()
    assert {p["slug"] for p in products} == {"kara-shai", "zhusan", "matcha"}
    assert client.get("/api/products/baursak").json()["price"] == 650
    assert client.get("/api/products/nope").status_code == 404


def test_product_filters_validation(client):
    assert client.get("/api/products", params={"min_price": 5000, "max_price": 100}).status_code == 422
    assert client.get("/api/products", params={"category": "DROP TABLE"}).status_code == 422
    assert client.get("/api/products", params={"q": "чай"}).status_code == 200


def test_stores(client):
    stores = client.get("/api/stores", params={"city": "Алматы"}).json()
    assert len(stores) == 3 and stores[0]["tags"] == ["Drive", "Wi-Fi"]


# ---------- auth ----------
def test_register_login_me(client):
    headers = register(client)
    me = client.get("/api/users/me", headers=headers).json()
    assert me["email"] == "aigerim@mail.kz" and me["stars"] == 0
    r = client.post("/api/auth/login", json={"email": "AIGERIM@mail.kz", "password": "steppe-wind-42"})
    assert r.status_code == 200 and r.json()["user"]["id"] == me["id"]


def test_register_duplicate_and_validation(client):
    register(client)
    r = client.post("/api/auth/register", json={"email": "aigerim@mail.kz", "password": "12345678", "full_name": "X"})
    assert r.status_code == 409
    r = client.post("/api/auth/register", json={"email": "bad", "password": "1", "full_name": " "})
    assert r.status_code == 422
    assert {e["field"] for e in r.json()["errors"]} >= {"email", "password"}


def test_login_lockout_after_failures(client):
    register(client)
    for _ in range(5):
        r = client.post("/api/auth/login", json={"email": "aigerim@mail.kz", "password": "wrong-pass"})
        assert r.status_code == 401
    r = client.post("/api/auth/login", json={"email": "aigerim@mail.kz", "password": "steppe-wind-42"})
    assert r.status_code == 429 and int(r.headers["retry-after"]) > 0


def test_protected_endpoints_require_token(client):
    assert client.get("/api/users/me").status_code == 401
    assert client.get("/api/orders").status_code == 401
    assert client.get("/api/users/me", headers={"Authorization": "Bearer junk"}).status_code == 401


def test_demo_user_from_seed_can_login(client):
    r = client.post("/api/auth/login", json={"email": "demo@dala.kz", "password": "dala-demo-2026"})
    assert r.status_code == 200 and r.json()["user"]["stars"] == 120


# ---------- orders ----------
def test_guest_order(client):
    r = order(client, [("bal-latte", 1), ("baursak", 2)])
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["status"] == "PAID" and body["total"] == 1850 + 2 * 650
    assert body["stars_earned"] == 0  # guests do not collect stars


def test_member_order_earns_stars_and_notification(client):
    headers = register(client)
    r = order(client, [("bean-dala", 1)], headers, payment_method="card")
    assert r.status_code == 201
    earned = r.json()["stars_earned"]
    assert earned in (11, 22)  # 5900 // 500, doubled on Wednesdays
    assert client.get("/api/users/me", headers=headers).json()["stars"] == earned
    notes = client.get("/api/users/me/notifications", headers=headers).json()
    assert len(notes) == 1 and "оплачен" in notes[0]["message"]
    assert [o["id"] for o in client.get("/api/orders", headers=headers).json()] == [r.json()["id"]]


def test_duplicate_lines_are_merged(client):
    r = order(client, [("espresso", 1), ("espresso", 2)])
    assert r.json()["items"] == [{"product_slug": "espresso", "name": "Эспрессо", "quantity": 3, "unit_price": 750}]


def test_promo_codes(client):
    r = order(client, [("bean-alatau", 1)], promo_code="dala10")
    assert (r.json()["discount"], r.json()["total"], r.json()["promo_code"]) == (740, 6660, "DALA10")
    assert order(client, [("cookie", 1)], promo_code="NAURYZ500").status_code == 422
    assert order(client, [("cookie", 1)], promo_code="NOPE").status_code == 422


def test_order_validation_errors(client):
    assert order(client, [("unicorn-latte", 1)]).status_code == 404
    assert order(client, []).status_code == 422
    assert order(client, [("espresso", 0)]).status_code == 422
    assert order(client, [("espresso", 1)], payment_method="crypto").status_code == 422
    assert order(client, [("espresso", 60), ("espresso", 60)]).status_code == 422


def test_payment_declined_is_recorded(client):
    headers = register(client)
    r = order(client, [("gift-altyn", 40)], headers, payment_method="card")  # 400 000 ₸ > card limit
    assert r.status_code == 402 and r.json()["code"] == "payment_failed"
    failed = client.get(f"/api/orders/{r.json()['order_id']}", headers=headers).json()
    assert failed["status"] == "FAILED"
    assert client.get("/api/users/me", headers=headers).json()["stars"] == 0


def test_cancel_refunds_and_revokes_stars(client):
    headers = register(client)
    placed = order(client, [("gift-nauryz", 1)], headers).json()
    r = client.post(f"/api/orders/{placed['id']}/cancel", headers=headers)
    assert r.status_code == 200 and r.json()["status"] == "CANCELLED"
    assert client.get("/api/users/me", headers=headers).json()["stars"] == 0
    assert client.post(f"/api/orders/{placed['id']}/cancel", headers=headers).status_code == 409


def test_cannot_touch_someone_elses_order(client):
    owner = register(client, email="owner@mail.kz")
    other = register(client, email="other@mail.kz")
    placed = order(client, [("espresso", 1)], owner).json()
    assert client.get(f"/api/orders/{placed['id']}", headers=other).status_code == 404
    assert client.post(f"/api/orders/{placed['id']}/cancel", headers=other).status_code == 404


def test_unavailable_product_conflict(client, database):
    from app.db.models import Product

    with database.session_scope() as s:
        s.query(Product).filter_by(slug="matcha").update({"is_available": False})
    assert order(client, [("matcha", 1)]).status_code == 409


# ---------- admin (factory) ----------
def test_admin_creates_product_via_factory(client):
    body = {"kind": "drink", "category_slug": "coffee", "slug": "raf-kurt", "name": "Раф с куртом",
            "name_kz": "Құрт раф", "price": 1990, "size_ml": 350}
    assert client.post("/api/admin/products", json=body).status_code == 403
    assert client.post("/api/admin/products", json=body, headers={"X-Admin-Key": "wrong"}).status_code == 403
    r = client.post("/api/admin/products", json=body, headers=ADMIN)
    assert r.status_code == 201 and r.json()["kind"] == "drink"
    assert client.post("/api/admin/products", json=body, headers=ADMIN).status_code == 409
    assert client.post("/api/admin/products", json={**body, "slug": "x", "size_ml": None}, headers=ADMIN).status_code == 422
    assert client.post("/api/admin/products", json={**body, "category_slug": "nope"}, headers=ADMIN).status_code == 404


# ---------- subscriptions ----------
def test_subscription_idempotent(client):
    for _ in range(2):
        r = client.post("/api/subscriptions", json={"email": "news@mail.kz"})
        assert r.status_code == 202 and r.json() == {"status": "subscribed"}
    assert client.post("/api/subscriptions", json={"email": "nope"}).status_code == 422
