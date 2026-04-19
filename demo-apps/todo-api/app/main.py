"""Todo List API — FastAPI application entry point."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import todos

app = FastAPI(
    title="Todo List API",
    description="A simple, fast Todo List REST API built with FastAPI.",
    version="0.1.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(todos.router, prefix="/api/v1/todos", tags=["Todos"])


@app.get("/")
async def root():
    return {"message": "Welcome to the Todo List API", "docs": "/docs"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
