"""
Health check and status routes
"""
from fastapi import APIRouter
from typing import Dict

router = APIRouter()


@router.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Excel AI Processing System",
        "version": "1.0.0"
    }


@router.get("/")
async def root() -> Dict[str, str]:
    """Root endpoint"""
    return {
        "message": "Excel AI Processing System API",
        "docs": "/docs",
        "health": "/api/health"
    }
