from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field, field_validator
from app.database import get_connection
import psycopg

app = FastAPI()

class TaskCreate(BaseModel):
    title: str = Field(min_length=1)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        if not value.strip():
            raise ValueError("Title must not be blank")
        return value

class TaskUpdate(BaseModel):
    completed: bool

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/ready")
def ready():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1").fetchone()

        return {"status": "ready"}

    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

@app.get("/tasks")
def get_tasks():
    with get_connection() as conn:
        result = conn.execute(
            "SELECT id, title, completed FROM tasks ORDER BY id"
        ).fetchall()

        return result

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    with get_connection() as conn:
        result = conn.execute(
            """
            INSERT INTO tasks (title)
            VALUES (%s)
            RETURNING id, title, completed
            """,
            (task.title,)
        ).fetchone()

        return result

@app.patch("/tasks/{id}")
def update_task(id: int, task: TaskUpdate):
    with get_connection() as conn:
        result = conn.execute(
            """
            UPDATE tasks
            SET completed = %s
            WHERE id = %s
            RETURNING id, title, completed
            """,
            (task.completed, id)
        ).fetchone()

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        return result

@app.delete("/tasks/{id}", status_code=204)
def delete_task(id: int):
    with get_connection() as conn:
        result = conn.execute(
            """
            DELETE FROM tasks
            WHERE id = %s
            RETURNING id
            """,
            (id,)
        ).fetchone()

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        return Response(status_code=204)