"""
FastAPI Main Application Template

Customize this template based on the user's project requirements.
Replace <ProjectName>, <entity>, and other placeholders.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import routers
# from app.routes import <entity>

app = FastAPI(
    title="<ProjectName> API",
    description="<Project description>",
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
# app.include_router(<entity>.router, prefix="/api/v1/<entities>", tags=["<Entities>"])


@app.get("/")
async def root():
    return {"message": "Welcome to <ProjectName> API", "docs": "/docs"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
