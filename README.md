# 💰 Smart Expense Tracker

A full-stack personal finance management application with a **Flask REST API** backend and a **React** frontend. Track your income and expenses, visualize spending patterns, filter transactions, and monitor monthly trends — all in one place.

---

## 📸 Overview

**Smart Expense Tracker** lets you:
- Add and delete **income/expense transactions**
- View a real-time **financial summary** (total income, expenses, and balance)
- Explore **analytics** — category breakdowns and monthly trends
- **Filter** transactions by type, category, date range, and amount
- Currencies displayed in the **Indian (INR) format**

---

## 🏗️ Project Structure

```
expenseTrack/
├── backend/                    # Flask REST API
│   ├── app/
│   │   ├── __init__.py         # Flask app factory with CORS
│   │   ├── db.py               # SQLite database setup & connection
│   │   ├── models.py           # Transaction model
│   │   ├── routes.py           # API route definitions
│   │   └── services.py         # Business logic & DB queries
│   ├── data/
│   │   └── expense.db          # SQLite database (auto-created)
│   ├── tests/
│   │   └── test_api.py         # API test suite (pytest)
│   ├── requirements.txt
│   └── run.py                  # App entry point
│
└── frontend/                   # React SPA
    ├── public/
    ├── src/
    │   ├── App.js              # Main component (all UI logic)
    │   ├── App.css
    │   ├── index.js
    │   └── index.css
    └── package.json
```

---

## 🛠️ Tech Stack

| Layer      | Technology                            |
|------------|---------------------------------------|
| Frontend   | React 19, Lucide React (icons), Tailwind CSS |
| Backend    | Python, Flask 3.0, Flask-CORS         |
| Database   | SQLite (via Python's built-in `sqlite3`) |
| Testing    | pytest, requests                      |

---

## ⚙️ Getting Started

### Prerequisites

- **Node.js** (v18+) and **npm**
- **Python** 3.9+

---

### 🔧 Backend Setup

```bash
# Navigate to the backend directory
cd backend

# Create and activate a virtual environment
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the Flask server
python run.py
```

The backend will start at: **http://127.0.0.1:5000**

> The SQLite database (`data/expense.db`) is created automatically on first run.

---

### 🎨 Frontend Setup

```bash
# Navigate to the frontend directory
cd frontend

# Install dependencies
npm install

# Start the development server
npm start
```

The React app will open at: **http://localhost:3000**

> Make sure the backend is running before starting the frontend.

---

## 🌐 API Reference

Base URL: `http://127.0.0.1:5000`

### Transactions

| Method | Endpoint                    | Description                    |
|--------|-----------------------------|--------------------------------|
| `GET`  | `/transactions`             | Get all transactions           |
| `GET`  | `/transactions/<id>`        | Get a transaction by ID        |
| `POST` | `/add`                      | Add a new transaction          |
| `DELETE` | `/transactions/<id>`      | Delete a transaction by ID     |

#### `POST /add` — Request Body

```json
{
  "amount": 1500.00,
  "type": "expense",
  "category": "Food",
  "date": "2025-04-12",
  "note": "Lunch at a restaurant"
}
```

- `type`: must be `"income"` or `"expense"`
- `amount`: must be a positive number
- `date`: format `YYYY-MM-DD`
- `note`: optional

---

### Analytics

| Method | Endpoint                  | Query Params              | Description                       |
|--------|---------------------------|---------------------------|-----------------------------------|
| `GET`  | `/analytics/monthly`      | `year`, `month`           | Monthly income/expense summary    |
| `GET`  | `/analytics/category`     | `type` (income/expense)   | Breakdown by category             |
| `GET`  | `/analytics/trends`       | `months` (default: 6)     | Income/expense trends over months |

---

### Filtering

| Method | Endpoint   | Query Params                                                                 |
|--------|------------|------------------------------------------------------------------------------|
| `GET`  | `/filter`  | `category`, `type`, `start_date`, `end_date`, `min_amount`, `max_amount`    |

**Example:**
```
GET /filter?type=expense&category=Food&start_date=2025-01-01&end_date=2025-04-30
```

---

## 📊 Data Model

### Transaction

| Field        | Type      | Required | Description                        |
|--------------|-----------|----------|------------------------------------|
| `id`         | Integer   | Auto     | Primary key                        |
| `amount`     | Float     | ✅       | Positive numeric value             |
| `type`       | String    | ✅       | `"income"` or `"expense"`          |
| `category`   | String    | ✅       | Category label                     |
| `date`       | String    | ✅       | Date in `YYYY-MM-DD` format        |
| `note`       | String    | ❌       | Optional user note                 |
| `created_at` | Timestamp | Auto     | Auto-set on insert                 |

---

### Available Categories

| Type      | Categories                                                              |
|-----------|-------------------------------------------------------------------------|
| Expense   | Food, Rent, Transport, Utilities, Entertainment, Healthcare, Shopping, Travel, Other |
| Income    | Salary, Freelance, Investment, Gift, Other                              |

---

## 🧪 Running Tests

```bash
# Make sure the backend server is running first
python run.py

# In a separate terminal, run the test suite
cd backend
pytest tests/test_api.py -v
```

---

## 📝 License

This project is open-source and available for personal and educational use.
