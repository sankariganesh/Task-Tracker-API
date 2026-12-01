# Module 05 – Python Application Development: Notes

## Framework and API basics
- FastAPI is a Python framework for building APIs.
- An endpoint is a URL path combined with an HTTP method.
- HTTP methods used here: GET (read), POST (create), PUT (update), DELETE (remove).
- REST APIs exchange data commonly in JSON format.

## Database
- SQLite is a lightweight relational database stored in a local file.
- The `tasks` table stores an ID, title, description, and completion status.
- SQL parameter placeholders (`?`) are used to avoid inserting user data directly into SQL strings.

## CRUD operations in this project
- Create: `POST /tasks`
- Read: `GET /tasks` and `GET /tasks/{task_id}`
- Update: `PUT /tasks/{task_id}`
- Delete: `DELETE /tasks/{task_id}`

## Authentication and validation
- A demo API key is required in the `X-API-Key` header for task endpoints.
- Pydantic validates incoming data, including required title and length limits.
- Missing/invalid API key returns HTTP 401.
- Invalid request data returns HTTP 422.
- Missing task returns HTTP 404.

## Testing and documentation
- pytest is used for automated tests.
- FastAPI automatically provides interactive documentation at `/docs` and schema documentation at `/redoc`.
- Endpoint tests cover API access, CRUD flow, and invalid input.

## Production reminder
The demo key is intentionally simple. Production applications should load secrets from environment variables and use a secure authentication strategy.
