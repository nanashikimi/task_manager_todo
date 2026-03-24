# Task Manager API

A simple task management backend built with FastAPI.

## Features
- Create tasks
- Get all tasks
- Get a task by ID
- Update tasks
- Delete tasks
- Filter tasks by status
- Get overdue tasks
- View task statistics

## Technologies
- Python
- FastAPI
- Pydantic
- Uvicorn
- Pytest

## Project Structure
```text
app/
  main.py
  routes.py
  schemas.py
  storage.py

tests/
  test_tasks.py
```

## Run project
```bash
python -m uvicorn app.main:app --reload
```

## Run tests
```bash
py -m pytest
```