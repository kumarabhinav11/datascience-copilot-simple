# React + Python Django Basic Query Project

A small full-stack starter project demonstrating how a **React (Vite)** frontend queries a **Python Django** ORM backend using URL query parameters (`q`, `category`, `status`, `min_price`, `max_price`, `in_stock`, and `sort`).

## Project Structure

```text
django-react-query/
├── backend/
│   ├── api/
│   │   ├── management/commands/seed_items.py
│   │   ├── migrations/0001_initial.py
│   │   ├── admin.py
│   │   ├── middleware.py
│   │   ├── models.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── config/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── manage.py
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.css
        ├── App.jsx
        └── main.jsx
```

## API Endpoints

- `GET /api/health/` — health check (`{"status": "ok"}`)
- `GET /api/items/` — query items with optional parameters:
  - `q` — case-insensitive search across `name`, `description`, and `category`
  - `category` — exact category filter (case-insensitive)
  - `status` — `active`, `draft`, or `archived`
  - `min_price` / `max_price` — decimal price range
  - `in_stock` — `true` to filter `stock > 0`
  - `sort` — `created_at`, `-created_at`, `name`, `-name`, `price`, `-price`, `stock`, `-stock`
- `POST /api/items/` — create a new item
- `DELETE /api/items/<id>/` — delete an item

## Running Locally

### 1. Backend (Django)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_items
python manage.py test
python manage.py runserver
```

The Django API runs at `http://127.0.0.1:8000`.

### 2. Frontend (React + Vite)

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api/*` requests directly to `http://127.0.0.1:8000`.
