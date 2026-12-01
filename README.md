# Task Tracker REST API (Module 05)

A REST API built with **FastAPI** and **SQLite**. It supports task CRUD, API-key authentication, request validation, endpoint testing, and automatic API documentation.


## Features
- Create, read, update, and delete tasks (CRUD)
- SQLite database storage
- API-key authentication using `X-API-Key` header
- Pydantic request validation
- Interactive Swagger documentation at `/docs`
- Automated endpoint tests with pytest

## Project structure
```text
module05_task_api/
├── app/
│   └── main.py
├── tests/
│   └── test_api.py
├── requirements.txt
└── README.md
```

## Setup and run
1. Install Python 3.10+.
2. Create and activate a virtual environment (optional but recommended).
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```
5. Open API docs: http://127.0.0.1:8000/docs

## Authentication
Use the following demo API key in the `X-API-Key` request header:
```text
module05-demo-key
```
**Demo only:** replace the hard-coded key with an environment variable before deployment.

## Endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API health message |
| POST | `/tasks` | Create a task |
| GET | `/tasks` | List all tasks |
| GET | `/tasks/{task_id}` | Get one task |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

All `/tasks` endpoints require `X-API-Key`. Responses use JSON. Common status codes: `201` created, `200` successful read/update, `204` successful delete, `401` invalid/missing key, `404` task not found, and `422` validation error.

## Example request
```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-API-Key: module05-demo-key" \
  -d '{"title":"Finish Module 05","description":"Build and test the API"}'
```

## Run tests
From the project root:
```bash
pytest -q
```

## Notes
This is a learning/demo project. The API key is hard-coded for convenience and is not suitable for production. Use secure secret management, HTTPS, and stronger authentication for real deployments.
