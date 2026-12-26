# DALA Coffee ☕
Команда: Садық Нұрсұлтан, Биданов Али, Шайдуев Мирас.
Видео защиты на ютубе: https://youtu.be/csS_HjUjUQU

Сайт кофейни с казахской айдентикой в пиксельном стиле: меню, интерактивная «карта
степи», корзина, оплата заказа, аккаунты и бонусы «Жұлдыз».

- **Фронтенд:** HTML + CSS + JavaScript (`dala-coffee/`)
- **Бэкенд:** Python 3.13, FastAPI, SQLAlchemy 2, SQLite (`backend/`)
- **Запуск:** Docker (рекомендуется) или локально через Python

Есть два способа запуска. Выберите **один**:

| Способ | Что нужно установить | Для кого |
|---|---|---|
| [A. Docker](#способ-a--docker-рекомендуется) | только Docker Desktop | самый быстрый, не нужен Python |
| [B. Локально через Python](#способ-b--локально-через-python) | Python 3.11+ | для разработки и запуска тестов |

---

## Шаг 0. Получите проект

Склонируйте репозиторий (или скачайте и распакуйте ZIP) и перейдите в папку проекта:

```bash
git clone <адрес-репозитория> dala-coffee-project
cd dala-coffee-project
```

> Все команды ниже выполняются из **корня проекта**, где лежат `Dockerfile` и
> этот `README.md`, если не указано другое.

---

## Способ A — Docker (рекомендуется)

### A1. Установите Docker

Скачайте и установите [Docker Desktop](https://www.docker.com/products/docker-desktop/)
(Windows / macOS) или Docker Engine (Linux). Запустите Docker Desktop и подождите, пока
он загрузится.

Проверьте установку:

```bash
docker --version
docker compose version
```

Обе команды должны вывести номер версии. Ошибка `Cannot connect to the Docker daemon`
означает, что Docker Desktop не запущен.

### A2. Создайте файл с настройками `.env`

В приложении есть секретные ключи, и в репозиторий они не попадают. Создайте файл из
шаблона:

**macOS / Linux:**
```bash
cp backend/.env.example backend/.env
```
**Windows (PowerShell):**
```powershell
copy backend\.env.example backend\.env
```

Сгенерируйте два случайных ключа (команду запустите два раза):

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

> Если Python не установлен, подойдёт любая случайная строка длиннее 32 символов.

Откройте `backend/.env` в любом редакторе и вставьте ключи:

```env
DALA_SECRET_KEY=<первый сгенерированный ключ>
DALA_ADMIN_API_KEY=<второй сгенерированный ключ>
```

Остальные строки оставьте как есть.

### A3. Соберите и запустите контейнер

```bash
docker compose up --build -d
```

Первая сборка занимает 1–3 минуты (скачивается Python и зависимости). Последующие
запуски почти мгновенные.

Проверьте, что контейнер работает:

```bash
docker compose ps
```

В колонке `STATUS` должно появиться `Up … (healthy)`. Сразу после старта там может быть
`(health: starting)`: подождите 10–20 секунд.

### A4. Откройте сайт

👉 **http://localhost:8000**

Дальше переходите к разделу [«Что проверить после запуска»](#что-проверить-после-запуска).

### A5. Полезные команды Docker

| Команда | Что делает |
|---|---|
| `docker compose logs -f` | показать логи сервера (выход: `Ctrl+C`) |
| `docker compose down` | остановить. **Заказы и аккаунты сохранятся** |
| `docker compose up -d` | запустить снова без пересборки |
| `docker compose up --build -d` | пересобрать после изменения кода |
| `docker compose down -v` | остановить и **удалить базу данных** (следующий запуск создаст её заново с демо-данными) |
| `docker build --target test .` | прогнать тесты и проверку безопасности внутри Docker |

---

## Способ B — Локально через Python

### B1. Установите Python

Нужен **Python 3.11 или новее** (проверено на 3.13): [python.org/downloads](https://www.python.org/downloads/).
На Windows при установке отметьте галочку **«Add Python to PATH»**.

Проверьте:

```bash
python --version      # macOS/Linux может понадобиться python3
```

### B2. Перейдите в папку бэкенда

```bash
cd backend
```

### B3. Создайте виртуальное окружение и установите зависимости

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

> Если PowerShell пишет «выполнение сценариев отключено», один раз выполните
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` и повторите активацию.

После активации в начале строки терминала появится `(.venv)`. **Каждый раз в новом
окне терминала** окружение нужно активировать заново (вторая команда из блока выше).

### B4. Создайте файл `.env`

Как в шаге [A2](#a2-создайте-файл-с-настройками-env), только вы уже в папке `backend`:

```bash
cp .env.example .env          # Windows: copy .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"   # запустите дважды
```

Вставьте два ключа в `.env` (`DALA_SECRET_KEY` и `DALA_ADMIN_API_KEY`).

### B5. Создайте базу данных

```bash
python scripts/init_db.py
```

Ожидаемый результат: `Database ready: ./dala.db`. Команда создаёт таблицы из
`sql/schema.sql` и заполняет их меню, кофейнями и демо-аккаунтом из `sql/seed.sql`.

> ⚠️ Повторный запуск **удаляет все заказы и аккаунты** и создаёт базу заново.

### B6. Запустите сервер

```bash
uvicorn app.main:app --reload
```

Когда появится строка `Uvicorn running on http://127.0.0.1:8000`, откройте:

👉 **http://localhost:8000**

Остановить сервер: `Ctrl+C`. Флаг `--reload` перезапускает сервер при изменении кода.

### B7. Тесты и проверка безопасности (по желанию)

```bash
pytest --cov                               # 70 тестов + покрытие кода
bandit -c pyproject.toml -r app scripts    # статический анализ безопасности
```

---

## Что проверить после запуска

1. **Сайт** — http://localhost:8000: меню, карта степи, корзина.
2. **Вход:** нажмите **«Войти»** (на телефоне — иконка человечка) и введите демо-аккаунт:

   | E-mail | Пароль |
   |---|---|
   | `demo@dala.kz` | `dala-demo-2026` |

   В шапке появится ваш баланс звёзд, например `★ 120 Демо`. Можно зарегистрировать и
   свой аккаунт через вкладку «Регистрация».
3. **Заказ:** добавьте напитки в корзину и нажмите «Оформить заказ». Звёзды начислятся
   сразу: 1 жұлдыз за каждые 500 ₸, по средам ×2.
4. **Аккаунт:** нажмите на `★ …` в шапке. Там заказы (с кнопкой отмены), уведомления и
   прогресс до награды.
5. **Документация API (Swagger)** — http://localhost:8000/docs. Там можно вызвать любой
   запрос кнопкой **Try it out**. Для защищённых запросов получите токен через
   `POST /api/auth/login` и вставьте его в **Authorize**.

**Промокоды:** `DALA10` (−10 %), `NAURYZ500` (−500 ₸ при заказе от 3 000 ₸).

> 💳 Оплата **симулированная**: реальные деньги не списываются. Чтобы проверить отказ
> платежа, оплатите картой (`"payment_method": "card"`) заказ дороже 300 000 ₸.

---

## Частые проблемы

| Проблема | Решение |
|---|---|
| `Cannot connect to the Docker daemon` | Запустите Docker Desktop и подождите загрузки |
| `env file … backend/.env not found` | Не выполнен шаг A2: создайте `backend/.env` |
| `Field required … secret_key` или `String should have at least 32 characters` | В `.env` нет `DALA_SECRET_KEY`/`DALA_ADMIN_API_KEY` или ключ короче 32 / 16 символов |
| `Address already in use` / `port is already allocated` | Порт 8000 занят (например, запущены сразу Docker и локальный сервер). Остановите один из них или запустите на другом порту: `uvicorn app.main:app --port 8001`, в Docker поменяйте `"8000:8000"` на `"8001:8000"` в `docker-compose.yml` |
| `no such table: products` | База не создана: выполните `python scripts/init_db.py` (шаг B5) |
| `ModuleNotFoundError: No module named 'fastapi'` | Не активировано виртуальное окружение (шаг B3) |
| `python: command not found` (macOS/Linux) | Используйте `python3` |
| Кнопка «Войти» пишет «работает, когда сайт открыт через сервер» | Вы открыли `index.html` двойным кликом. Откройте сайт через http://localhost:8000 |
| Сессия пропала через час | Это нормально: токен действует 60 минут. Просто войдите снова |
| 5 неверных паролей — вход заблокирован | Защита от перебора: подождите 15 минут или перезапустите сервер |

---

## Структура проекта

```
.
├── README.md               ← вы здесь
├── Dockerfile              ← сборка образа (runtime + test)
├── docker-compose.yml      ← запуск контейнера, порт 8000, volume для базы
├── docker-entrypoint.sh    ← создаёт базу при первом старте и запускает сервер
├── dala-coffee/            ← фронтенд
│   ├── index.html
│   ├── css/style.css       ← пиксельная дизайн-система (токены)
│   └── js/main.js          ← меню, карта, корзина, вход, работа с API
└── backend/                ← бэкенд
    ├── app/                ← код FastAPI (API, сервисы, паттерны, модели)
    ├── sql/                ← schema.sql и seed.sql
    ├── scripts/init_db.py  ← создание базы
    ├── tests/              ← 70 тестов
    ├── docs/DESIGN.md      ← техническая документация (паттерны, БД, тесты, SAST)
    ├── .env.example        ← шаблон настроек
    └── README.md           ← описание API
```

## Что дальше

- **Описание всех API-запросов:** [`backend/README.md`](backend/README.md) или http://localhost:8000/docs
- **Архитектура, паттерны проектирования, схема БД, тесты:** [`backend/docs/DESIGN.md`](backend/docs/DESIGN.md)
- **Без сервера:** можно открыть `dala-coffee/index.html` двойным кликом. Сайт заработает
  в демо-режиме (без входа и без сохранения заказов).
