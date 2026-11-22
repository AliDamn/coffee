# DALA Coffee — backend

FastAPI + SQLAlchemy 2 + SQLite. Каталог меню, кофейни, аккаунты с бонусами «Жұлдыз»,
оформление и отмена заказов с оплатой через симулированные платёжные шлюзы.
Тот же сервер раздаёт фронтенд из `../dala-coffee`.

Проектная документация по шаблону ТЗ (паттерны, БД, тесты, SAST): [`docs/DESIGN.md`](docs/DESIGN.md).

## Установка и запуск

1. **Требования:** Python 3.11+ (проверено на 3.13), SQLite 3.35+ (входит в Python).
2. Перейдите в папку и создайте окружение:
   ```bash
   cd backend
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements-dev.txt
   ```
3. **Настройки:** скопируйте `.env.example` → `.env` и задайте секреты:
   ```bash
   cp .env.example .env
   python -c "import secrets; print(secrets.token_urlsafe(48))"   # → DALA_SECRET_KEY
   ```
4. **База данных** из `sql/schema.sql` + `sql/seed.sql`:
   ```bash
   python scripts/init_db.py            # или: sqlite3 dala.db < sql/schema.sql && sqlite3 dala.db < sql/seed.sql
   ```
5. **Запуск:**
   ```bash
   uvicorn app.main:app --reload
   ```
   Сайт: http://localhost:8000 · Swagger: http://localhost:8000/docs
   Демо-аккаунт (только локально): `demo@dala.kz` / `dala-demo-2026`.
6. **Тесты, покрытие, SAST:**
   ```bash
   pytest --cov                               # 70 тестов, покрытие ~97 %
   bandit -c pyproject.toml -r app scripts    # SAST
   ```

## Docker

Из корня проекта (там лежат `Dockerfile` и `docker-compose.yml`):
```bash
cp backend/.env.example backend/.env     # задайте DALA_SECRET_KEY и DALA_ADMIN_API_KEY
docker compose up --build -d             # http://localhost:8000
docker compose logs -f                   # логи
docker compose down                      # остановить (данные в volume dala-data сохраняются)
docker compose down -v                   # остановить и удалить базу
docker build --target test .             # прогнать pytest + bandit внутри сборки
```
Образ: `python:3.13-slim`, непривилегированный пользователь `dala` (uid 10001),
read-only файловая система, `cap_drop: ALL`, healthcheck на `/api/health`. SQLite лежит в
volume `/data` и создаётся из `schema.sql` + `seed.sql` при первом старте. Секреты
передаются через `backend/.env` и в образ не попадают.

## API

| Метод | Путь | Доступ | Описание |
|---|---|---|---|
| GET | `/api/health` | все | Проверка сервиса и БД |
| GET | `/api/categories` | все | Категории (и локации карты) |
| GET | `/api/products?category=&q=&min_price=&max_price=` | все | Поиск по меню |
| GET | `/api/products/{slug}` | все | Карточка позиции |
| GET | `/api/stores?city=` | все | Кофейни |
| POST | `/api/auth/register` | все | Регистрация → JWT |
| POST | `/api/auth/login` | все | Вход → JWT (блокировка 15 мин после 5 ошибок) |
| GET | `/api/users/me` | JWT | Профиль и баланс звёзд |
| GET | `/api/users/me/notifications` | JWT | Уведомления о заказах |
| POST | `/api/orders` | все / JWT | Заказ + оплата (`kaspi` \| `card`), промокод |
| GET | `/api/orders`, `/api/orders/{id}` | JWT | Мои заказы |
| POST | `/api/orders/{id}/cancel` | JWT | Отмена с возвратом средств |
| POST | `/api/subscriptions` | все | Подписка на новости |
| POST | `/api/admin/products` | `X-Admin-Key` | Новая позиция меню (Factory Method) |

Промокоды: `DALA10` (−10 %), `NAURYZ500` (−500 ₸ от 3 000 ₸). Звёзды: 1 за 500 ₸, по средам ×2.
Платёжные провайдеры **симулированы** (`app/services/payments/providers.py`): реальных списаний нет.
Лимиты для проверки отказа: Kaspi — 500 000 ₸, карта — 300 000 ₸.
