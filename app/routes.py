from datetime import date
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app import storage
from app.schemas import TaskCreate, TaskResponse, TaskStatus, TaskUpdate

router = APIRouter(tags=["Tasks"])


@router.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(task: TaskCreate):
    new_task = {
        "id": storage.next_id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "deadline": task.deadline,
    }
    storage.tasks.append(new_task)
    storage.next_id += 1
    return new_task


@router.get("/tasks", response_model=list[TaskResponse])
def get_tasks(status: Optional[TaskStatus] = Query(default=None)):
    if status is None:
        return storage.tasks
    return [task for task in storage.tasks if task["status"] == status]


@router.get("/tasks/overdue", response_model=list[TaskResponse])
def get_overdue_tasks():
    today = date.today()
    return [
        task
        for task in storage.tasks
        if task["deadline"] is not None
        and task["deadline"] < today
        and task["status"] != TaskStatus.done
    ]

@router.get("/tasks/stats")
def get_task_stats():
    total = len(storage.tasks)
    stats = {
        "total": total,
        "todo": 0,
        "in_progress": 0,
        "done": 0,
    }
    for task in storage.tasks:
        stats[task["status"]] += 1
    return stats
@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int):
    for task in storage.tasks:
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")


@router.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, updated_task: TaskUpdate):
    for task in storage.tasks:
        if task["id"] == task_id:
            update_data = updated_task.model_dump(exclude_unset=True)
            task.update(update_data)
            return task
    raise HTTPException(status_code=404, detail="Task not found")


@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    for index, task in enumerate(storage.tasks):
        if task["id"] == task_id:
            storage.tasks.pop(index)
            return
    raise HTTPException(status_code=404, detail="Task not found")
