# 🍔 Twiggy Genie — AI-Powered Food Ordering Platform

Twiggy Genie is an AI-powered food ordering platform that combines conversational AI with real-world food commerce workflows. Users can explore restaurants, discover dishes, manage their cart, preview orders and interact with the ordering system through a conversational interface.

The platform integrates a React frontend, FastAPI backend and a remote Model Context Protocol (MCP) server to enable AI-driven interactions with food ordering tools.

## ✨ Features

- **Restaurant Discovery:** Browse restaurants across multiple Indian cities.
- **Dish Search:** Search dishes by name, cuisine, dietary preference and price.
- **Conversational AI:** Interact with the food ordering platform using natural language.
- **User Authentication:** Register and log in to access user-specific functionality.
- **Shopping Cart:** Add dishes and manage cart items.
- **Order Preview:** Review cart details before placing an order.
- **Order Management:** Place, track and cancel orders.
- **MCP Integration:** Connect AI functionality with backend commerce tools through MCP.

## 🛠️ Tech Stack

| Component           | Technologies                 |
| ------------------- | ---------------------------- |
| Frontend            | React, Vite, Tailwind CSS    |
| Backend             | Python, FastAPI              |
| AI                  | Ollama, Qwen 2.5 3B          |
| AI Tool Integration | Model Context Protocol (MCP) |
| Database            | SQLite, SQLAlchemy           |
| Authentication      | JWT                          |
| HTTP Client         | HTTPX                        |

## 📊 Dataset

Twiggy Genie uses a food commerce dataset containing:

- 120 restaurants
- 3,000 dishes
- 6 Indian cities:
  - Bengaluru
  - Mumbai
  - Delhi
  - Hyderabad
  - Chennai
  - Pune

Dataset files include restaurant information, dish information and intent data.

## 🏗️ Project Architecture

```text
twiggy-genie/
│
├── backend/
│   └── app/
│       ├── models/
│       ├── routes/
│       ├── schemas/
│       ├── services/
│       ├── database.py
│       └── main.py
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── assets/
│       ├── App.jsx
│       ├── App.css
│       └── main.jsx
│
├── mcp-server/
│   ├── tools/
│   │   └── commerce_tools.py
│   ├── server.py
│   ├── agent.py
│   └── requirements.txt
│
├── dataset/
│   ├── dishes.csv
│   ├── dishes.json
│   ├── restaurants.csv
│   ├── restaurants.json
│   └── intents.json
│
├── evaluations/
├── .gitignore
└── README.md
```

## ⚙️ Local Setup

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/riya715/twiggy-genie.git
cd twiggy-genie
```

### 2. Set up the Python environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install backend dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Install MCP server dependencies

```bash
pip install -r mcp-server/requirements.txt
```

### 5. Configure environment variables

Create a `.env` file using the variables required by your local configuration.

Do not commit API keys, passwords, access tokens or other secrets to GitHub.

### 6. Start Ollama

Install and start Ollama, then pull the model:

```bash
ollama pull qwen2.5:3b
```

### 7. Start the FastAPI backend

From the project root:

```bash
uvicorn app.main:app --app-dir backend --reload --port 8000
```

### 8. Start the MCP server

Open another terminal:

```bash
cd mcp-server
python server.py
```

The MCP server uses Streamable HTTP transport on port `8001`.

Local MCP endpoint:

```text
http://127.0.0.1:8001/mcp
```

### 9. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL displayed by Vite, normally:

```text
http://localhost:5173
```

## 🔌 MCP Tools

Twiggy Genie exposes the following commerce tools through its MCP server:

| Tool                 | Description                  |
| -------------------- | ---------------------------- |
| `search_restaurants` | Search available restaurants |
| `get_menu`           | Retrieve a restaurant's menu |
| `search_dishes`      | Search dishes                |
| `add_to_cart`        | Add dishes to the cart       |
| `view_cart`          | View cart contents           |
| `preview_order`      | Preview an order             |
| `place_order`        | Place an order               |
| `track_order`        | Track an existing order      |
| `cancel_order`       | Cancel an order              |

## 🔐 Authentication

Twiggy Genie uses JWT-based authentication for user-specific operations. Authenticated requests use Bearer tokens.

Sensitive configuration and credentials should be stored in environment variables and must not be committed to the repository.

## Future Improvements

- Improve AI-based dish identification and recommendations.
- Strengthen authentication across all MCP commerce operations.
- Complete end-to-end order workflow validation.
- Deploy the frontend, backend and MCP server.
- Expand evaluation and automated testing.

## 👩‍💻 Author

**Riya Kumari**

GitHub: [@riya715](https://github.com/riya715)

Project Repository: [Twiggy Genie](https://github.com/riya715/twiggy-genie)

---

_Twiggy Genie — Making food discovery and ordering conversational with AI._
