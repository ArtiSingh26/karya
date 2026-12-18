from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI()

task_store = []
next_id = 1

class TaskCreate(BaseModel):
    title: str = Field(min_length=1)

class TaskUpdate(BaseModel):
    completed: bool

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tasks")
def get_tasks():
    return task_store

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    global next_id

    new_task = {
        "id": next_id,
        "title": task.title,
        "completed": False
    }

    task_store.append(new_task)
    next_id += 1

    return new_task

@app.patch("/tasks/{id}")
def update_task(id: int, task: TaskUpdate):
    for existing_task in task_store:
        if existing_task["id"] == id:
            existing_task["completed"] = task.completed
            return existing_task

    raise HTTPException(
        status_code=404,
        detail="Task not found"
    )

@app.delete("/tasks/{id}", status_code=204)
def delete_task(id: int):
    for existing_task in task_store:
        if existing_task["id"] == id:
            task_store.remove(existing_task)
            return Response(status_code=204)

    raise HTTPException(
        status_code=404,
        detail="Task not found"
    )