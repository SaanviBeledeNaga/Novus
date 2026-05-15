# FastAPI Development Guide

## Overview
FastAPI is a modern, high-performance Python web framework for building APIs.
It is based on standard Python type hints and provides automatic documentation.

## Key Features
- **Fast**: One of the fastest Python frameworks, on par with NodeJS and Go.
- **Automatic docs**: Swagger UI at /docs, ReDoc at /redoc.
- **Type safety**: Full editor support, autocomplete, error checking.
- **Async**: Native async/await support.
- **Validation**: Automatic request/response validation with Pydantic.

## Basic Application Structure
```python
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel

app = FastAPI(title="My API", version="1.0.0")

class Item(BaseModel):
    name: str
    price: float

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/items", response_model=Item)
async def create_item(item: Item):
    return item
```

## Dependency Injection
```python
from fastapi import Depends

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/users")
async def get_users(db = Depends(get_db)):
    return db.query(User).all()
```

## Error Handling
```python
from fastapi import HTTPException

@app.get("/item/{item_id}")
async def get_item(item_id: int):
    item = db.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
```

## Background Tasks
```python
from fastapi import BackgroundTasks

def send_email(email: str):
    # Long-running task
    pass

@app.post("/send")
async def send(background_tasks: BackgroundTasks, email: str):
    background_tasks.add_task(send_email, email)
    return {"message": "Email will be sent"}
```

## Middleware
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Performance Tips
1. Use async functions for I/O bound operations
2. Use connection pooling for databases (SQLAlchemy async)
3. Cache expensive computations with lru_cache or Redis
4. Set appropriate response_model to limit data serialization
5. Use streaming responses for large payloads
