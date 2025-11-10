"""
Basic tests for Universal Unity API
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "Universal Unity" in response.json()["message"]


def test_health():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_api_docs():
    """Test API documentation endpoint"""
    response = client.get("/docs")
    assert response.status_code == 200


def test_dev_tools_browser_automator():
    """Test BrowserAutomator endpoint"""
    response = client.post(
        "/api/v1/dev-tools/browser-automator/test",
        json={
            "url": "https://example.com",
            "screenshot": True,
            "pdf_report": False
        }
    )
    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_ai_chatflow():
    """Test ChatFlow Builder endpoint"""
    response = client.post(
        "/api/v1/ai-automation/chatflow/send",
        json={
            "message": "Hello",
            "context": {}
        }
    )
    assert response.status_code == 200
    assert response.json()["status"] == "success"

