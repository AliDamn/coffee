# DALA Coffee — Technical Specification (Design Patterns)

> Материал для заполнения шаблона ТЗ. Нумерация разделов совпадает с шаблоном.
> Разделы 10, 11 и Appendix C заполняет команда.

## 1 DALA Coffee — сайт кофейни с казахской айдентикой

**1.1 Что делает сайт.** Показывает меню (вкладки и интерактивная «карта степи»), сезонные
напитки, кофейни по городам и подарочные карты. Гость или участник программы «Жұлдыз
Rewards» собирает корзину, оплачивает заказ (Kaspi QR или карта) и может отменить его с
возвратом средств. Участники получают звёзды и уведомления о заказах.

**1.2 Какую проблему решает.** Онлайн-заказ без очереди у кассы, единая программа
лояльности для сети кофеен в 6 городах и актуальные цены и наличие из одной базы данных
вместо цен, зашитых в страницу.

**1.3 Ожидаемые результаты.** Гость оформляет заказ не более чем в 3 действия. Цены
считаются на сервере (клиент не может их подменить). Каждое изменение статуса заказа
сохраняется в БД вместе с историей платежей.

## 2 Requirements

### 2.1 Functional Requirements

| # | Система должна… | Где реализовано |
|---|---|---|
| 1 | Показывать меню с фильтрами по категории, названию (рус./каз.) и диапазону цены; скрывать недоступные позиции | `GET /api/products`, `ProductRepository.search` |
| 2 | Регистрировать пользователя по e-mail и паролю (≥ 8 символов) и выдавать JWT-токен | `POST /api/auth/register` |
| 3 | Принимать заказ гостя или участника, пересчитывать цены на сервере и отклонять заказ, если позиции нет или она недоступна | `OrderService.place_order` |
| 4 | Применять промокод (процентный или фиксированный с минимальной суммой) и отклонять неизвестный код | `pricing.py` (Strategy) |
| 5 | Проводить оплату через выбранный шлюз; при отказе сохранять заказ со статусом FAILED и возвращать 402 | `adapters.py`, `OrderService` |
| 6 | Начислять участнику 1 жұлдыз за каждые 500 ₸ (по средам ×2) и создавать уведомление при оплате | `LoyaltyObserver`, `NotificationObserver` |
| 7 | Отменять только оплаченный заказ его владельца, оформлять возврат и списывать начисленные звёзды (баланс не уходит ниже 0) | `OrderService.cancel_order` |
| 8 | Позволять администратору добавлять позиции меню с проверкой правил для каждого типа (напиток / выпечка / зерно / подарочная карта) | `POST /api/admin/products`, Factory Method |

### 2.2 Non-Functional Requirements

| # | Категория | Требование (с числом) | Как обеспечено / проверено |
|---|---|---|---|
| 1 | Безопасность | После 5 неверных паролей вход по этому e-mail блокируется на 15 минут; ответ 429 с `Retry-After` | `LoginAttemptLimiter`, тест `test_login_lockout_after_failures` |
| 2 | Безопасность | Пароли хранятся как PBKDF2-SHA256, 600 000 итераций, соль 16 байт; JWT живёт 60 минут | `security.py`, `config.py` |
| 3 | Безопасность | 0 находок High/Medium в SAST (Bandit) перед сдачей; все SQL-запросы параметризованы | `docs/sast/*`, раздел 7.4 |
| 4 | Надёжность | Заказ, платёж, звёзды и уведомление пишутся в одной транзакции: сбой на любом шаге откатывает всё | `OrderService`, `OrderEventBus.publish` |
| 5 | Производительность | Каталог (`GET /api/products`, 24 позиции) отвечает за ≤ 200 мс (p95) при 50 одновременных пользователях | *Цель.* Нагрузочный тест не проводился (см. Risks) |
| 6 | Доступность | Аптайм ≥ 99,5 % в месяц (простой ≤ 3 ч 39 мин); `/api/health` проверяет и БД | *Цель для продакшена.* Health-check реализован |
| 7 | Масштабируемость | При переходе на PostgreSQL пул держит 10 + 20 соединений с `pre_ping`; приложение не хранит состояние сессии (JWT) | `Database._setup` |
| 8 | Удобство | Фронтенд соответствует WCAG 2.2 AA: контраст ≥ 4,5 : 1, работа с клавиатуры | см. дизайн-систему фронтенда |

## 3 Use Cases

### 3.1 UC-1: Оформление заказа
| Поле | Содержание |
|---|---|
| Актор | Гость или участник Жұлдыз Rewards |
| Предусловие | Пользователь на сайте, в корзине есть хотя бы одна позиция |
| Основной поток | 1. Пользователь нажимает «Оформить заказ». 2. Система проверяет позиции и наличие. 3. Система считает сумму и скидку по промокоду. 4. Система создаёт заказ (PENDING) и запрашивает оплату у шлюза. 5. Шлюз подтверждает → статус PAID. 6. Участнику начисляются звёзды и приходит уведомление. 7. Пользователь видит номер заказа и сумму |
| Альтернативный поток | Гость оформляет заказ без входа: заказ сохраняется без `user_id`, звёзды не начисляются |
| Исключительный поток | Шлюз отклоняет платёж → заказ FAILED, платёж FAILED, ответ 402, корзина не очищается, кнопка показывает «Повторить». Позиции нет → 404, позиция недоступна → 409 |
| Постусловие | Заказ PAID, платёж SUCCEEDED, баланс звёзд обновлён |

### 3.2 UC-2: Отмена заказа с возвратом
| Поле | Содержание |
|---|---|
| Актор | Авторизованный участник |
| Предусловие | Есть заказ в статусе PAID, принадлежащий пользователю |
| Основной поток | 1. Пользователь запрашивает отмену. 2. Система проверяет владельца и статус. 3. Система запрашивает возврат у шлюза. 4. Платёж → REFUNDED, заказ → CANCELLED. 5. Начисленные звёзды списываются. 6. Создаётся уведомление |
| Альтернативный поток | — |
| Исключительный поток | Чужой или несуществующий заказ → 404. Заказ не в статусе PAID → 409. Шлюз не провёл возврат → 402, изменений нет |
| Постусловие | Заказ CANCELLED, деньги возвращены, звёзды списаны |

### 3.3 UC-3: Поиск по меню на «карте степи»
| Поле | Содержание |
|---|---|
| Актор | Любой посетитель |
| Предусловие | Открыт сайт |
| Основной поток | 1. Пользователь выбирает локацию (клик / тап / стрелки). 2. Фронтенд показывает позиции категории с актуальными ценами из `GET /api/products`. 3. Пользователь добавляет позицию в корзину |
| Альтернативный поток | Фильтр по цене или названию через `?min_price=&max_price=&q=` |
| Исключительный поток | API недоступен → сайт работает в демо-режиме с локальными данными. В категории нет позиций → пустое состояние «караван ещё в пути» |
| Постусловие | Позиция в корзине |

### UML sequence diagram — оформление и отмена

```plantuml
@startuml
actor "Пользователь" as User
participant "Сайт (JS)" as Site
participant "FastAPI\nOrderService" as API
participant "PaymentGateway\n(Adapter)" as Pay
participant "OrderEventBus\n(Observer)" as Bus
database "DB" as DB

== Оформление заказа ==
User -> Site: «Оформить заказ»
Site -> API: POST /api/orders
API -> DB: SELECT products (цены, наличие)
API -> DB: INSERT order (PENDING), items
API -> Pay: pay(order_ref, total)
Pay --> API: PaymentResult(success)
API -> DB: INSERT payment (SUCCEEDED), UPDATE order → PAID
API -> Bus: publish(order.paid)
Bus -> DB: users.stars += N; INSERT notification
API -> DB: COMMIT
API --> Site: 201 OrderOut
Site --> User: «Рахмет! Заказ №… оплачен»

alt #LightPink Отмена
User -> Site: «Отменить»
Site -> API: POST /api/orders/{id}/cancel
API -> DB: SELECT order (владелец, PAID)
API -> Pay: refund(external_id)
Pay --> API: PaymentResult(success)
API -> DB: payment → REFUNDED, order → CANCELLED
API -> Bus: publish(order.cancelled)
Bus -> DB: users.stars -= N; INSERT notification
API -> DB: COMMIT
API --> Site: 200 OrderOut
end
@enduml
```

## 4 Design Pattern Catalog

### 4.1 Factory Method (Creational)
| | |
|---|---|
| **Problem** | У позиций меню разные инварианты: напитку нужен объём, зерну вес, подарочной карте номинал с шагом 500 ₸. Без паттерна в эндпоинте админки и в сидинге росла бы цепочка `if kind == …` |
| **Why this pattern** | Общий алгоритм (`create`: общая валидация, установка `kind`) остаётся в базовом классе, а шаг «построить продукт своего типа» переопределяют подклассы. Простая фабрика с `if` нарушала бы Open/Closed. Abstract Factory избыточна: семейств продуктов нет |
| **Participants** | Creator → `ProductCreator`; ConcreteCreator → `DrinkCreator`, `FoodCreator`, `BeansCreator`, `GiftCardCreator`; Product → `Product` (ORM); factory method → `_make()` |
| **Location** | `app/services/product_factory.py`; клиент: `app/api/routes/catalog.py::create_product` |
| **Benefits** | Новый тип = новый класс + строка в реестре. Правила каждого типа тестируются отдельно |
| **Trade-offs** | +4 класса. Реестр `_CREATORS` всё же сопоставляет строку `kind` с классом |

```plantuml
@startuml
abstract class ProductCreator {
  +kind: str
  +create(spec: ProductSpec): Product
  #{abstract} _make(spec): Product
}
class DrinkCreator { #_make(spec) }
class FoodCreator { #_make(spec) }
class BeansCreator { #_make(spec) }
class GiftCardCreator { #_make(spec) }
class Product
ProductCreator <|-- DrinkCreator
ProductCreator <|-- FoodCreator
ProductCreator <|-- BeansCreator
ProductCreator <|-- GiftCardCreator
ProductCreator ..> Product : creates
@enduml
```
```python
class ProductCreator(ABC):
    def create(self, spec: ProductSpec) -> Product:
        if spec.price <= 0:
            raise ValidationFailed("Цена должна быть больше нуля")
        product = self._make(spec)          # factory method
        product.kind = self.kind
        return product

class DrinkCreator(ProductCreator):
    kind = ProductKind.DRINK
    def _make(self, spec):
        if spec.size_ml is None or not 50 <= spec.size_ml <= 1000:
            raise ValidationFailed("Для напитка нужен объём 50–1000 мл")
        return self._base(spec, size_ml=spec.size_ml, weight_g=None)
```

### 4.2 Singleton (Creational)
| | |
|---|---|
| **Problem** | `Engine` SQLAlchemy владеет пулом соединений. Несколько движков означали бы несколько пулов, лишние соединения и рассинхрон настроек |
| **Why this pattern** | Нужен ровно один объект на процесс, доступный из зависимостей FastAPI, скриптов и тестов. Модульная глобальная переменная не даёт контролировать момент создания и сброс в тестах |
| **Participants** | Singleton → `Database` (`__new__` с double-checked locking, `instance()`, `reset()`) |
| **Location** | `app/db/database.py`; клиенты: `app/api/deps.py::get_db`, `app/main.py` |
| **Benefits** | Один пул, одно место конфигурации (SQLite pragmas, параметры пула), потокобезопасность |
| **Trade-offs** | Глобальное состояние, тестам нужен `Database.reset()`. Повторный вызов с другим URL молча вернёт старый экземпляр (это проверяет тест) |

```plantuml
@startuml
class Database <<Singleton>> {
  -{static} _instance: Database
  -{static} _lock: Lock
  +engine: Engine
  +session_factory: sessionmaker
  +{static} instance(): Database
  +session_scope(): Session
  +{static} reset()
}
Database --> "1" Engine : owns pool
@enduml
```
```python
def __new__(cls, url=None, echo=False):
    if cls._instance is None:
        with cls._lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._setup(url or cls._default_url(), echo)
                cls._instance = instance
    return cls._instance
```

### 4.3 Adapter (Structural)
| | |
|---|---|
| **Problem** | Два платёжных SDK несовместимы: Kaspi QR принимает тиыны и возвращает dict, эквайринг карт принимает `Decimal` с валютой и бросает исключения. `OrderService` не должен знать эти детали |
| **Why this pattern** | SDK изменить нельзя. Адаптер переводит их интерфейс в наш `PaymentGateway`. Facade не подходит: нужна общая замена, а не упрощение одного API |
| **Participants** | Target → `PaymentGateway`; Adapter → `KaspiQRAdapter`, `CardAcquirerAdapter`; Adaptee → `KaspiQRClient`, `CardAcquirerClient`; Client → `OrderService` |
| **Location** | `app/services/payments/adapters.py`, `providers.py` |
| **Benefits** | Новый провайдер = новый адаптер. В тестах SDK подменяется шпионом |
| **Trade-offs** | Лишний слой. Специфичные возможности SDK (частичный возврат) не видны через общий интерфейс |

```plantuml
@startuml
interface PaymentGateway {
  +pay(order_ref, amount_kzt): PaymentResult
  +refund(external_id): PaymentResult
}
class KaspiQRAdapter
class CardAcquirerAdapter
class KaspiQRClient { +create_payment(order, amount_tiyn): dict }
class CardAcquirerClient { +charge(amount: Decimal, currency, ref): str }
PaymentGateway <|.. KaspiQRAdapter
PaymentGateway <|.. CardAcquirerAdapter
KaspiQRAdapter o-- KaspiQRClient
CardAcquirerAdapter o-- CardAcquirerClient
OrderService --> PaymentGateway
@enduml
```
```python
class CardAcquirerAdapter(PaymentGateway):
    def pay(self, order_ref: str, amount_kzt: int) -> PaymentResult:
        try:
            charge_id = self._client.charge(Decimal(amount_kzt), "KZT", order_ref)
        except CardDeclined as exc:
            return PaymentResult(False, None, f"Карта отклонена: {exc}")
        return PaymentResult(True, charge_id)
```

### 4.4 Observer (Behavioral)
| | |
|---|---|
| **Problem** | После оплаты или отмены нужно сделать несколько независимых вещей (звёзды, уведомление, аудит), и список будет расти (push, e-mail). Прямые вызовы раздули бы `OrderService` |
| **Why this pattern** | Subject не знает подписчиков. Новая реакция подключается одной строкой в `build_event_bus`. Очередь сообщений (Celery/Kafka) для учебного масштаба избыточна |
| **Participants** | Subject → `OrderEventBus`; Observer → `OrderObserver`; ConcreteObservers → `LoyaltyObserver`, `NotificationObserver`, `AuditLogObserver`; Event → `OrderEvent` |
| **Location** | `app/services/events.py`; публикация: `app/services/order_service.py` |
| **Benefits** | Низкая связность, каждый наблюдатель тестируется отдельно (TC-01) |
| **Trade-offs** | Порядок подписки важен (звёзды до текста уведомления). Наблюдатели синхронны и работают в той же транзакции: медленный наблюдатель замедлит оформление |

```plantuml
@startuml
class OrderEventBus {
  +subscribe(type, observer)
  +unsubscribe(type, observer)
  +publish(event)
}
interface OrderObserver { +update(event) }
class LoyaltyObserver { -earning: StarEarningStrategy }
class NotificationObserver
class AuditLogObserver
OrderEventBus o-- "*" OrderObserver
OrderObserver <|.. LoyaltyObserver
OrderObserver <|.. NotificationObserver
OrderObserver <|.. AuditLogObserver
LoyaltyObserver --> StarEarningStrategy
@enduml
```
```python
def publish(self, event: OrderEvent) -> None:
    for observer in list(self._observers[event.type]):
        observer.update(event)
```

### 4.5 Strategy (Behavioral)
| | |
|---|---|
| **Problem** | Скидки бывают процентные и фиксированные (с минимальной суммой), начисление звёзд стандартное или удвоенное по средам. Набор акций меняется чаще кода оформления |
| **Why this pattern** | Алгоритм выбирается в рантайме (по промокоду или дню недели) и подменяется без изменения клиента. `if/elif` по кодам смешал бы все правила в одной функции |
| **Participants** | Strategy → `DiscountStrategy`, `StarEarningStrategy`; ConcreteStrategy → `NoDiscount`, `PercentageDiscount`, `FixedAmountDiscount`, `StandardEarning`, `DoubleStarsWednesday`; Context → `OrderService`, `LoyaltyObserver` |
| **Location** | `app/services/pricing.py` |
| **Benefits** | Каждое правило — маленький тестируемый класс. Время для «среды» внедряется через `clock`, поэтому тест детерминирован |
| **Trade-offs** | Промокоды хранятся в коде (`PROMO_CODES`), а не в БД: новая акция требует деплоя |

```plantuml
@startuml
interface DiscountStrategy { +discount_for(subtotal): int }
class NoDiscount
class PercentageDiscount { -percent }
class FixedAmountDiscount { -amount; -min_subtotal }
DiscountStrategy <|.. NoDiscount
DiscountStrategy <|.. PercentageDiscount
DiscountStrategy <|.. FixedAmountDiscount
interface StarEarningStrategy { +stars_for(total): int }
class StandardEarning
class DoubleStarsWednesday { -base; -clock }
StarEarningStrategy <|.. StandardEarning
StarEarningStrategy <|.. DoubleStarsWednesday
DoubleStarsWednesday o-- StarEarningStrategy
OrderService --> DiscountStrategy
@enduml
```
```python
strategy = discount_strategy_for(promo_code)          # NoDiscount / Percentage / Fixed
discount = min(max(strategy.discount_for(subtotal), 0), subtotal)
```

### 4.6 Pattern Summary
| # | Pattern | Category | Problem solved | Main classes |
|---|---|---|---|---|
| 1 | Factory Method | Creational | Создание позиций меню с правилами по типу | `ProductCreator`, `DrinkCreator`… |
| 2 | Singleton | Creational | Один пул соединений на процесс | `Database` |
| 3 | Adapter | Structural | Несовместимые платёжные SDK | `KaspiQRAdapter`, `CardAcquirerAdapter` |
| 4 | Observer | Behavioral | Реакции на события заказа | `OrderEventBus`, `LoyaltyObserver` |
| 5 | Strategy | Behavioral | Сменные алгоритмы скидок и звёзд | `DiscountStrategy`, `StarEarningStrategy` |
| + | Repository | Architectural (DAL) | Изоляция доступа к БД | `SQLAlchemyRepository`, `OrderRepository`… |

## 5 Database Design

### 5.1 Database Overview
**SQLite 3** через **SQLAlchemy 2.0** (ORM + Core, драйвер `sqlite3` из стандартной
библиотеки). Почему: не требует сервера, база — один файл, удобно для лабораторной и CI.
Схема и запросы написаны так, чтобы перейти на PostgreSQL, сменив одну строку
`DALA_DATABASE_URL` (для Postgres нужны драйвер `psycopg` и DDL с `IDENTITY` вместо
`AUTOINCREMENT`). Подключение: `Database` (Singleton) создаёт `Engine` и `sessionmaker`.
Каждый HTTP-запрос получает свою сессию через зависимость `get_db`.

### 5.2 Entity-Relationship Diagram
```plantuml
@startuml
hide circle
entity users { *id : INTEGER <<PK>> ; email : VARCHAR(255) <<UQ>> ; password_hash ; full_name ; stars ; created_at }
entity categories { *id <<PK>> ; slug <<UQ>> ; name ; map_location }
entity products { *id <<PK>> ; category_id <<FK>> ; slug <<UQ>> ; name ; name_kz ; description ; kind ; price ; size_ml ; weight_g ; is_available }
entity stores { *id <<PK>> ; city ; name ; address ; opens_at ; closes_at ; tags }
entity orders { *id <<PK>> ; user_id <<FK>> ; status ; subtotal ; discount ; total ; promo_code ; payment_method ; stars_earned ; created_at ; updated_at }
entity order_items { *id <<PK>> ; order_id <<FK>> ; product_id <<FK>> ; quantity ; unit_price }
entity payments { *id <<PK>> ; order_id <<FK>> ; provider ; external_id ; amount ; status ; created_at }
entity notifications { *id <<PK>> ; user_id <<FK>> ; order_id <<FK>> ; message ; is_read ; created_at }
entity subscriptions { *id <<PK>> ; email <<UQ>> ; created_at }
categories ||--o{ products
users |o--o{ orders
orders ||--|{ order_items
products ||--o{ order_items
orders ||--o{ payments
users ||--o{ notifications
orders |o--o{ notifications
@enduml
```

### 5.3 Data Dictionary
Полные DDL с ограничениями: `sql/schema.sql`. Основные таблицы:

**Table: `users`** — участники программы лояльности
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | INTEGER | PK, autoincrement | Идентификатор |
| email | VARCHAR(255) | NOT NULL, UNIQUE | Логин (поиск без учёта регистра) |
| password_hash | VARCHAR(255) | NOT NULL | `pbkdf2_sha256$итерации$соль$хеш` |
| full_name | VARCHAR(100) | NOT NULL | Имя |
| stars | INTEGER | NOT NULL, DEFAULT 0, CHECK ≥ 0 | Баланс жұлдыз |
| created_at | DATETIME | NOT NULL, DEFAULT now | Дата регистрации |

**Table: `categories`** — категории меню и локации карты
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | INTEGER | PK | |
| slug | VARCHAR(40) | NOT NULL, UNIQUE | `coffee`, `cold`, … |
| name | VARCHAR(60) | NOT NULL | Название |
| map_location | VARCHAR(60) | NULL | Локация на «карте степи» |

**Table: `products`** — позиции меню
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | INTEGER | PK | |
| category_id | INTEGER | FK → categories.id, NOT NULL | Категория |
| slug | VARCHAR(60) | NOT NULL, UNIQUE | Публичный id (совпадает с фронтендом) |
| name / name_kz | VARCHAR(100) | NOT NULL | Название рус./каз. |
| description | TEXT | NOT NULL | Описание |
| kind | VARCHAR(10) | CHECK IN (drink, food, beans, gift) | Тип (Factory Method) |
| price | INTEGER | NOT NULL, CHECK > 0 | Цена, ₸ |
| size_ml / weight_g | INTEGER | NULL | Объём / вес |
| is_available | BOOLEAN | NOT NULL, DEFAULT TRUE | В наличии |

**Table: `orders`** — заказы
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | INTEGER | PK | |
| user_id | INTEGER | FK → users.id, NULL, ON DELETE SET NULL | NULL = гость |
| status | VARCHAR(12) | CHECK IN (PENDING, PAID, FAILED, CANCELLED) | Статус |
| subtotal / discount / total | INTEGER | NOT NULL, CHECK ≥ 0 | Суммы, ₸ |
| promo_code | VARCHAR(20) | NULL | Применённый код |
| payment_method | VARCHAR(20) | NOT NULL | `kaspi` / `card` |
| stars_earned | INTEGER | NOT NULL, DEFAULT 0 | Начислено звёзд |
| created_at / updated_at | DATETIME | NOT NULL | Время |

**Table: `order_items`** — строки заказа
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | INTEGER | PK | |
| order_id | INTEGER | FK → orders.id, ON DELETE CASCADE | Заказ |
| product_id | INTEGER | FK → products.id | Позиция |
| quantity | INTEGER | CHECK 1–99 | Количество |
| unit_price | INTEGER | CHECK > 0 | Цена на момент заказа |

**Table: `payments`** — попытки оплаты и возвраты
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | INTEGER | PK | |
| order_id | INTEGER | FK → orders.id, ON DELETE CASCADE | Заказ |
| provider | VARCHAR(20) | NOT NULL | Шлюз |
| external_id | VARCHAR(64) | NULL | id транзакции у провайдера |
| amount | INTEGER | NOT NULL | Сумма, ₸ |
| status | VARCHAR(12) | CHECK IN (SUCCEEDED, FAILED, REFUNDED) | Статус |
| created_at | DATETIME | NOT NULL | Время |

Также: **`stores`** (кофейни: city, name, address, opens_at, closes_at, tags),
**`notifications`** (user_id FK, order_id FK NULL, message, is_read),
**`subscriptions`** (email UNIQUE).

### 5.4 Data Access Layer
| | |
|---|---|
| **Pattern used** | Repository: `SQLAlchemyRepository[T]` + конкретные репозитории (`app/repositories/`), собранные в `Repositories` поверх одной сессии |
| **Connection management** | Singleton `Database` с одним `Engine`. Для SQLite: `check_same_thread=False`, `PRAGMA foreign_keys=ON`; для серверных СУБД: `QueuePool` 10 + 20, `pool_pre_ping`, `pool_recycle=1800`. Одна сессия на HTTP-запрос |
| **Transaction handling** | Один use case = одна транзакция с явным `commit` в сервисе: оформление (заказ + строки + платёж + звёзды + уведомление), отмена (возврат + статусы + списание звёзд), регистрация, подписка, создание позиции. Ошибка до `commit` → `rollback` в `get_db`. Начисление звёзд выполняется атомарно в SQL: `stars = stars + :n` |
| **Security** | Только выражения SQLAlchemy, все значения передаются bound-параметрами. В `LIKE` экранируются `%` и `_`. Секреты (`DALA_SECRET_KEY`, `DALA_ADMIN_API_KEY`, `DALA_DATABASE_URL`) берутся из переменных окружения / `.env` (в `.gitignore`), без значений по умолчанию |
| **Setup scripts** | `sql/schema.sql`, `sql/seed.sql`; запуск `python scripts/init_db.py`. Тест `test_schema_sql_matches_orm_models` проверяет, что DDL совпадает с ORM |

## 6 Interfaces
Сайт (`dala-coffee/`): главная с сезонными напитками, Жұлдыз Rewards, «карта степи», меню
с вкладками, подарочные карты, кофейни, подписка, корзина-drawer. REST API описан в
`README.md`, интерактивная документация Swagger доступна на `/docs`.

### 6.1 External Interfaces
| Интерфейс | Назначение |
|---|---|
| Kaspi QR (симуляция `KaspiQRClient`) | Оплата и возврат; реальный SDK подключается новым адаптером |
| Эквайринг карт (симуляция `CardAcquirerClient`) | Оплата и возврат картой |
| Google Fonts | Шрифт Press Start 2P для фронтенда |
| Файлы `sql/*.sql`, `.env` | Создание БД и конфигурация |

## 7 Testing

### 7.1 Test Strategy
* **Unit** (pytest): каждый паттерн, стратегии, адаптеры со шпионами вместо SDK, security.
* **Integration** (pytest + FastAPI `TestClient`): HTTP → сервисы → репозитории → SQLite
  в памяти, созданная из настоящих `schema.sql` + `seed.sql`.
* **Manual / smoke**: `uvicorn`, вход демо-пользователем, заказ с промокодом, проверка в
  браузере, что фронтенд получает каталог из API.
* Запуск: `pytest --cov` → **70 passed**.

### 7.2 Test Cases
| ID | Component | Description | Expected result | Status |
|---|---|---|---|---|
| TC-01 | Observer | Подписать два наблюдателя и опубликовать событие | Оба получают уведомление | Pass |
| TC-02 | Repository | Сохранить пользователя и загрузить в новой сессии | Данные совпадают | Pass |
| TC-03 | Singleton | 20 потоков создают `Database` | Один экземпляр | Pass |
| TC-04 | Factory Method | Напиток без объёма | `ValidationFailed` | Pass |
| TC-05 | Adapter | Kaspi: 1 850 ₸ | SDK получает 185 000 тиын | Pass |
| TC-06 | Strategy | `DoubleStarsWednesday` в среду / вторник | 6 / 3 звезды за 1 500 ₸ | Pass |
| TC-07 | API / Order | Оплата картой 400 000 ₸ | 402, заказ FAILED, звёзды 0 | Pass |
| TC-08 | API / Cancel | Отмена оплаченного заказа | CANCELLED, звёзды списаны, повторная отмена → 409 | Pass |
| TC-09 | Security | 5 неверных паролей | 6-я попытка → 429 + Retry-After | Pass |
| TC-10 | Security | Чужой заказ | 404 на просмотр и отмену | Pass |
| TC-11 | Repository | Поиск `%`, `_`, `' OR 1=1 --` | Пустой результат, без инъекции | Pass |
| TC-12 | Schema | `schema.sql` против ORM | Таблицы, колонки, NULL, FK совпадают | Pass |

### 7.3 Coverage
`pytest --cov` (coverage.py, branch coverage), источник — пакет `app`:
**97 %** строк и ветвей (1051 statements, 14 missed). Непокрытые места — ветки
SQLite/PostgreSQL в `Database._setup` и защитные проверки симулированных провайдеров.

### 7.4 Security Analysis (SAST)
| | |
|---|---|
| SAST tool and version | Bandit 1.9.4 |
| Scan 1 date | 22 November 2026 — `docs/sast/bandit-scan1-2026-11-22.txt` |
| Scan 2 date (before submission) | *заполнить при повторном запуске* |
| CI integration | No (команда для CI: `bandit -c pyproject.toml -r app scripts`) |

| Severity | Scan 1 (app + scripts) | Scan 1 incl. tests |
|---|---|---|
| High | 0 | 0 |
| Medium | 0 | 0 |
| Low | 0 | 154 |

| ID | Finding / rule | Location | Severity | Decision | Reason |
|---|---|---|---|---|---|
| S-01 | B101 assert_used (138) | `tests/*` | Low | False positive | `assert` — штатный механизм pytest, в прод-коде не используется |
| S-02 | B105/B106/B107 hardcoded password (16) | `tests/*` | Low | Accepted risk | Тестовые пароли и ключи для in-memory БД, не секреты продакшена |
| S-03 | — | `sql/seed.sql` | — | Accepted risk | Демо-аккаунт хранится только как PBKDF2-хеш; удалить перед продакшеном |

**Lessons learned.** *Заполняет команда после второго скана.* Факт для опоры: B608 (SQL
injection) не срабатывает, потому что все запросы строятся выражениями SQLAlchemy, а
`init_db.py` выполняет статические SQL-файлы без подстановки значений.

## 8 Installation and Run Instructions
См. `backend/README.md` (Python 3.11+, `pip install -r requirements-dev.txt`, `.env`,
`python scripts/init_db.py`, `uvicorn app.main:app`, `pytest --cov`).

## 9 Risks and Limitations
| Risk / limitation | Impact | Mitigation or future work |
|---|---|---|
| Платёжные шлюзы симулированы | High | Подключить реальные SDK новыми адаптерами, добавить webhook-подтверждения |
| Лимитер входа в памяти процесса | Medium | При нескольких инстансах перенести в Redis |
| Нет нагрузочного тестирования (NFR-5) | Medium | Locust/k6 сценарий для `/api/products` и `/api/orders` |
| Наблюдатели синхронные, в одной транзакции | Low | Outbox-таблица + фоновый воркер для push/e-mail |
| Промокоды хранятся в коде | Low | Таблица `promo_codes` со сроками действия |
| Нет rate limiting и graceful degradation по RPS | Medium | Reverse proxy (nginx) / `slowapi` |
| JWT хранится в `localStorage` (доступен JS при XSS) | Medium | Смягчено строгим CSP (`script-src 'self'`) и коротким сроком токена (60 мин); в будущем — httpOnly cookie + refresh-токен |

## 10 Reflection
*Заполняет команда.* Подсказка для пункта «где отказались от паттерна»: для выбора шлюза
(`gateway_for`) и стратегии скидки по промокоду используется простой словарь-реестр, а не
Abstract Factory или Chain of Responsibility, потому что вариантов мало и они не образуют
семейств.

## 11 Team Contributions
*Заполняет команда.*

## Appendix
**A. Source code structure**
```
backend/
├── app/
│   ├── main.py                  # create_app, middleware, error handlers, static
│   ├── core/                    # config (env), errors, security (PBKDF2, JWT, limiter)
│   ├── db/                      # database.py (Singleton), models.py (ORM)
│   ├── repositories/            # Repository pattern (DAL)
│   ├── services/
│   │   ├── product_factory.py   # Factory Method
│   │   ├── pricing.py           # Strategy
│   │   ├── events.py            # Observer
│   │   ├── order_service.py     # use cases + transactions
│   │   └── payments/            # Adapter (adapters.py) + simulated SDKs (providers.py)
│   └── api/                     # schemas, deps, routes (auth, catalog, orders)
├── sql/                         # schema.sql, seed.sql
├── scripts/init_db.py
├── tests/                       # unit + integration (70 tests)
└── docs/                        # DESIGN.md, sast/
```
**C. AI tool disclosure.** *Заполняет команда: укажите использованные AI-инструменты
и для чего (например, генерация каркаса бэкенда, тестов и черновика документации).*
