"""Tests for the main FastAPI application."""

from fastapi import FastAPI

from app.main import app


def test_app_creation():
    """Test that the app is created correctly."""
    assert isinstance(app, FastAPI)
    assert app.title == "AI Language Tutor"


def test_app_routes():
    """Test that the app has the expected routes."""
    routes = [route.path for route in app.routes]
    assert "/healthz" in routes
    assert "/" in routes


def test_health_check_endpoint():
    """Test the health check endpoint function."""
    # Test the endpoint function directly
    import asyncio

    from app.main import health_check

    result = asyncio.run(health_check())
    assert result["status"] == "ok"
    assert "service" in result


def test_root_endpoint():
    """Test the root endpoint function."""
    # Test the endpoint function directly
    import asyncio

    from app.main import root

    result = asyncio.run(root())
    assert "message" in result
    assert "version" in result
    assert "environment" in result
    assert result["version"] == "0.1.0"
