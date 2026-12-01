from contextlib import asynccontextmanager
from pathlib import Path
import sqlite3
from typing import Optional
from fastapi import FastAPI, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
DB_PATH = Path(__file__).resolve().parent.parent / "tasks.db"
API_KEY = "Python REST API"
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
def initialize_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            completed INTEGER NOT NULL DEFAULT 0
        )""")
@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield
app = FastAPI(
    title="Task Tracker REST API",
    description="A beginner-friendly REST API with SQLite CRUD, API-key authentication, and validation.",
    version="1.0.0",
    lifespan=lifespan,
)
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    completed: bool = False
class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    completed: Optional[bool] = None
class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
def require_api_key(x_api_key: str = Header(default="")):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")
@app.get("/", tags=["Health"])
def root():
    return {"message": "Task Tracker API is running", "docs": "/docs"}
@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_api_key)], tags=["Tasks"])
def create_task(payload: TaskCreate, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute(
        "INSERT INTO tasks (title, description, completed) VALUES (?, ?, ?)",
        (payload.title, payload.description, int(payload.completed)),
    )
    db.commit()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return dict(row) | {"completed": bool(row["completed"])}
@app.get("/tasks", response_model=list[TaskResponse], dependencies=[Depends(require_api_key)], tags=["Tasks"])
def list_tasks(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    return [dict(row) | {"completed": bool(row["completed"])} for row in rows]
@app.get("/tasks/{task_id}", response_model=TaskResponse, dependencies=[Depends(require_api_key)], tags=["Tasks"])
def get_task(task_id: int, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return dict(row) | {"completed": bool(row["completed"])}
@app.put("/tasks/{task_id}", response_model=TaskResponse, dependencies=[Depends(require_api_key)], tags=["Tasks"])
def update_task(task_id: int, payload: TaskUpdate, db: sqlite3.Connection = Depends(get_db)):
    existing = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if existing is None:
        raise HTTPException(status_code=404, detail="Task not found")
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return dict(existing) | {"completed": bool(existing["completed"])}
    values = {"title": existing["title"], "description": existing["description"], "completed": bool(existing["completed"])}
    values.update(updates)
    db.execute(
        "UPDATE tasks SET title = ?, description = ?, completed = ? WHERE id = ?",
        (values["title"], values["description"], int(values["completed"]), task_id),
    )
    db.commit()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return dict(row) | {"completed": bool(row["completed"])}
@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_api_key)], tags=["Tasks"])
def delete_task(task_id: int, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return None