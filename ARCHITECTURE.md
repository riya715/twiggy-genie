# Twiggy Genie — System Architecture

## 1. Overview

Twiggy Genie is an AI-powered food discovery and ordering platform that allows users to interact with restaurants and food menus through a conversational interface.

The system combines a React frontend, FastAPI backend, SQLite database, local LLM and a remote Model Context Protocol (MCP) server.

The architecture separates user interaction, business logic, AI reasoning and commerce operations into independent components.

## 2. Technology Stack

| Layer              | Technology                |
| ------------------ | ------------------------- |
| Frontend           | React, Vite, Tailwind CSS |
| Backend API        | Python, FastAPI           |
| Database           | SQLite, SQLAlchemy        |
| AI Model           | Ollama, Qwen 2.5 3B       |
| Tool Integration   | Model Context Protocol    |
| MCP Transport      | Streamable HTTP           |
| Authentication     | JWT                       |
| HTTP Communication | HTTPX                     |

## 3. High-Level Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[Authentication]
    C --> E[AI Chat Service]
    E --> F[Ollama - Qwen 2.5 3B]
    E --> G[MCP Client]
    G --> H[MCP Server]
    H --> I[Commerce Tools]
    I --> C
    C --> J[SQLite Database]
```

## 4. Component Responsibilities

### 4.1 Frontend

The React frontend provides the user interface.

Responsibilities:

- User registration and login.
- Restaurant discovery.
- Dish browsing and searching.
- Conversational AI interaction.
- Cart and order interaction.
- Displaying AI responses.

The frontend communicates with the FastAPI backend through HTTP requests.

### 4.2 Backend

The FastAPI backend handles the application's business logic and API endpoints.

Main responsibilities:

- Authentication and JWT token generation.
- Restaurant and dish APIs.
- Cart management.
- Order management.
- AI chat endpoint.
- Database operations.

The backend uses SQLAlchemy to communicate with SQLite.

### 4.3 AI Agent

The AI agent uses the Qwen 2.5 3B model through Ollama.

Its responsibilities include:

- Understanding natural-language food requests.
- Selecting relevant commerce tools.
- Extracting tool arguments.
- Interpreting tool results.
- Handling follow-up interactions.

The AI agent can use MCP tools to interact with the commerce backend.

### 4.4 MCP Server

The MCP server exposes commerce operations as tools through Streamable HTTP transport.

The local MCP endpoint is:

`http://127.0.0.1:8001/mcp`

The server exposes the following tools:

| Tool               | Responsibility            |
| ------------------ | ------------------------- |
| search_restaurants | Find restaurants          |
| get_menu           | Retrieve restaurant menus |
| search_dishes      | Search food items         |
| add_to_cart        | Add items to the cart     |
| view_cart          | Retrieve cart contents    |
| preview_order      | Preview an order          |
| place_order        | Submit an order           |
| track_order        | Track an order            |
| cancel_order       | Cancel an order           |

The MCP server communicates with the FastAPI commerce APIs through HTTP requests.

## 5. Authentication Flow

Twiggy Genie uses JWT-based authentication.

The intended authentication flow is:

1. A user registers or logs in through the frontend.
2. The backend validates the credentials.
3. The backend generates a JWT access token.
4. The frontend stores the access token for authenticated requests.
5. Authenticated API requests include the token in the Authorization header.
6. The backend validates the token and identifies the current user.
7. User-specific cart and order operations are performed using the authenticated identity.

The MCP server is designed to receive the user's authentication context and forward the Bearer token when invoking user-specific commerce APIs.

User isolation is important: one user must never be able to access another user's cart or orders.

## 6. Commerce Workflow

### Restaurant and dish discovery

1. The user enters a natural-language food request.
2. The AI interprets the request.
3. The appropriate restaurant or dish search tool is selected.
4. The MCP server executes the tool.
5. Results are returned to the AI.
6. The AI presents relevant results to the user.

### Cart management

1. The user selects a dish.
2. The AI identifies the dish and quantity.
3. The add_to_cart tool is invoked.
4. The backend validates the request.
5. The cart is updated for the authenticated user.

### Order confirmation

1. The user requests an order preview.
2. The agent invokes preview_order.
3. The backend calculates the order details.
4. The agent presents the order summary.
5. The user explicitly confirms the order.
6. The place_order tool is invoked only after confirmation.
7. The backend creates the order and returns its details.

The confirmation step is intended to prevent accidental purchases.

## 7. Database Design

The application uses SQLite with SQLAlchemy models.

Main entities include:

- User
- Restaurant
- Dish
- Cart
- Order

The data model separates user accounts, restaurant information, food items, cart contents and order records.

User-specific commerce records should be associated with the authenticated user.

## 8. Dataset

The application uses a food commerce dataset containing:

- 120 restaurants.
- 3,000 dishes.
- Six Indian cities: Bengaluru, Mumbai, Delhi, Hyderabad, Chennai and Pune.

Dataset files:

- restaurants.csv
- restaurants.json
- dishes.csv
- dishes.json
- intents.json

## 9. Error Handling and Security

Important security considerations:

- JWT authentication for protected operations.
- User-specific access control.
- Server-side validation of commerce requests.
- Environment variables for sensitive configuration.
- No credentials or access tokens committed to GitHub.
- Validation of dish availability and order details.
- Explicit user confirmation before placing orders.
- Safe handling of untrusted restaurant and menu descriptions.

## 10. Evaluation and Testing

The application should be evaluated through reproducible tests covering:

- Authentication and user isolation.
- Restaurant and dish search.
- Dietary and allergen constraints.
- Budget constraints.
- Cart modifications.
- Order preview and confirmation.
- Order lifecycle.
- MCP connectivity and tool execution.
- Prompt-injection resistance.

Evaluation results should reflect actual test executions rather than assumed success.

## 11. Future Improvements

- Complete and validate authentication propagation across MCP operations.
- Improve multi-turn conversational state management.
- Strengthen allergen and dietary guardrails.
- Expand automated evaluation coverage.
- Deploy the frontend, backend and MCP server.
- Improve production monitoring and error reporting.

---

**Project:** Twiggy Genie  
**Author:** Riya Kumari  
**GitHub:** https://github.com/riya715/twiggy-genie
