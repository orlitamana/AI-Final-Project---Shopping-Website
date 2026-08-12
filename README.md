# 🛍️ AI Shopping Website — Final Project

An end-to-end shopping website with AI capabilities, built as a course final
project. The focus is on backend architecture, data modeling, and an AI chat
assistant — not on UI polish.

## ✨ Features

| Area | Description |
|---|---|
| **Catalog & search** | 12 seeded items. Search by one or more name keywords (OR logic), and filter by stock/price using `>`, `<`, `=` operators. Empty results are clearly notified to the user. |
| **Auth** | Register / login / logout / delete account. Passwords hashed with bcrypt. JWT-based session (stateless). Deleting an account cascades and removes all associated data (favorites, orders, chat history). |
| **Favorites** | Logged-in users can add/remove items to a personal favorites list. Duplicate-safe (unique constraint). Persists across logins. |
| **Orders** | Each user has at most one `TEMP` (pending, editable) order at a time, auto-created on first item add. Items can be added/removed, shipping address edited. Purchasing decrements stock and flips the order to `CLOSE` (read-only, historical). Stock is re-validated at purchase time to avoid race conditions. |
| **Stock management** | Items with 0 stock are shown (not hidden) with `stock: 0`, and cannot be added to an order — the user gets a clear, actionable error message. |
| **AI chat assistant** | Chat page backed by the OpenAI API. The assistant is given the live product catalog (including out-of-stock items) as context, so it can answer questions like *"What's the size of the basketball?"*. Limited to **5 prompts per session** (enforced server-side via Redis, not just in the UI). |
| **Caching** | Redis caches the unfiltered "get all items" response (the call that's identical for every visitor) and is invalidated automatically whenever stock changes (i.e. after a purchase). Redis also tracks the per-user chat prompt counter with a TTL to represent a "session". |
| **Bonus — ML insights** | A `RandomForestClassifier` (churn) and `RandomForestRegressor` (predicted 60-day spend) trained on a documented synthetic dataset, exposed via `GET /ml/predict`. See [`ml/`](./ml) for the standalone training pipeline + dataset, and [`backend/app/ml`](./backend/app/ml) for the production copy the API actually loads. |

## 🏗️ Architecture

```
┌────────────┐      HTTP/JSON      ┌──────────────┐        SQL        ┌─────────┐
│  Streamlit │ ──────────────────► │   FastAPI    │ ─────────────────►│  MySQL  │
│  Frontend  │ ◄────────────────── │   Backend    │ ◄─────────────────│         │
└────────────┘                     └──────┬───────┘                    └─────────┘
                                           │  cache / counters
                                           ▼
                                       ┌────────┐
                                       │ Redis  │
                                       └────────┘
                                           │
                                           ▼
                                    ┌──────────────┐
                                    │  OpenAI API  │  (chat assistant)
                                    └──────────────┘
```

The backend follows an MVC-style layered structure:

```
backend/app/
├── main.py            # FastAPI app, startup (create tables + seed data), CORS
├── config.py           # Settings (env-driven, pydantic-settings)
├── database.py          # SQLAlchemy engine/session ("Model" data layer)
├── redis_client.py       # Redis connection singleton
├── models.py              # SQLAlchemy ORM models (User, Item, Order, OrderItem, Favorite, ChatMessage)
├── schemas.py              # Pydantic request/response schemas
├── enums.py                 # OrderStatus, FilterOperator, ChatRole
├── security.py               # Password hashing + JWT
├── dependencies.py            # get_db, get_current_user (auth guard)
├── seed_data.py                # Demo catalog seeding
├── ml/                          # Bonus ML: feature extraction + train/load
└── routers/                      # "Controllers": auth, items, favorites, orders, chat, ml
```

## 🧰 Tech stack

- **Backend**: Python, FastAPI, SQLAlchemy, MySQL, Redis, JWT (python-jose), bcrypt (passlib)
- **Frontend**: Python, Streamlit (multipage app)
- **AI**: OpenAI Chat Completions API
- **ML (bonus)**: scikit-learn (RandomForest), pandas, joblib
- **Infra**: Docker & Docker Compose (4 services: `mysql`, `redis`, `backend`, `frontend`)

## 🚀 Running the project

1. Copy the environment template and fill in your OpenAI key:
   ```bash
   cp .env.example .env
   # edit .env and set OPENAI_API_KEY, and change JWT_SECRET to something random
   ```
2. Build and start everything:
   ```bash
   docker compose up --build
   ```
3. Open:
   - Frontend (Streamlit): http://localhost:8501
   - Backend API docs (Swagger): http://localhost:8000/docs

On first startup, the backend automatically creates the MySQL tables and
seeds 12 demo items (including a couple of intentionally out-of-stock items
to exercise that flow).

> **Note:** if `OPENAI_API_KEY` is not set, every other feature keeps working
> normally — only the chat assistant endpoint returns a clear
> "chat assistant is not available" message instead of failing silently.

## 🔑 API overview

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create account, returns JWT |
| POST | `/auth/login` | Login, returns JWT |
| POST | `/auth/logout` | Logout (client discards token) |
| DELETE | `/auth/me` | Delete account (cascades) |
| GET | `/items` | List/search/filter items (name, stock, price) |
| GET | `/favorites` | List current user's favorites |
| POST | `/favorites` | Add item to favorites |
| DELETE | `/favorites/{item_id}` | Remove item from favorites |
| GET | `/orders` | List user's orders (pending first, then history) |
| POST | `/orders/temp/items` | Add/update item quantity in pending order |
| DELETE | `/orders/temp/items/{item_id}` | Remove item from pending order |
| PATCH | `/orders/temp/address` | Update pending order's shipping address |
| DELETE | `/orders/temp` | Delete the whole pending order |
| POST | `/orders/temp/purchase` | Purchase pending order (decrements stock, closes order) |
| POST | `/chat/message` | Send a message to the AI assistant (max 5/session) |
| GET | `/chat/status` | Remaining prompts for the current session |
| GET | `/ml/predict` | Churn probability + predicted spend for current user |

Full interactive docs are auto-generated by FastAPI at `/docs`.

## 🧪 Testing edge cases covered

- Searching with no matches → `count: 0`, empty list, friendly UI notice.
- Adding an out-of-stock item to an order → `400` with explanit message.
- Ordering more than available stock → `400`, no partial order created.
- Purchasing when stock changed since the item was added → re-validated at purchase time.
- Deleting the last item from a pending order → the pending order itself is deleted.
- Registering with a duplicate username/email → `400`.
- Chat after exhausting 5 prompts → `429` with a clear message.
- Deleting a user account → favorites, orders, order items and chat history all cascade-delete.

## 📦 Repository structure

```
.
├── backend/            # FastAPI service
├── frontend/            # Streamlit app
├── ml/                    # Bonus: standalone dataset + training pipeline
├── docker-compose.yml
├── .env.example
└── README.md
```
