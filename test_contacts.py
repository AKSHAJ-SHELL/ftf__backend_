"""Tests for contact creation endpoint."""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from main import app
from schemas import ContactCreate

client = TestClient(app)


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@patch("database.get_contact_by_email", new_callable=AsyncMock)
@patch("database.create_contact", new_callable=AsyncMock)
def test_add_contact_success(mock_create, mock_get):
    """Test successful contact creation."""
    mock_get.return_value = None
    mock_create.return_value = {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "email": "test@nonprofit.org",
        "first_name": "John",
        "last_name": "Doe",
        "created_at": "2024-06-03T10:30:45Z",
    }

    response = client.post(
        "/api/contacts",
        json={
            "email": "test@nonprofit.org",
            "first_name": "John",
            "last_name": "Doe",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@nonprofit.org"
    assert data["first_name"] == "John"


@patch("database.get_contact_by_email", new_callable=AsyncMock)
def test_add_contact_duplicate(mock_get):
    """Test duplicate email handling."""
    mock_get.return_value = {
        "id": "existing-id",
        "email": "test@nonprofit.org",
        "first_name": "Jane",
        "last_name": None,
        "created_at": "2024-06-01T10:30:45Z",
    }

    response = client.post(
        "/api/contacts",
        json={
            "email": "test@nonprofit.org",
            "first_name": "John",
            "last_name": "Doe",
        },
    )

    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


@patch("database.get_all_contacts", new_callable=AsyncMock)
def test_list_contacts(mock_get_all):
    """Test listing all contacts."""
    mock_get_all.return_value = [
        {
            "id": "id1",
            "email": "alice@nonprofit.org",
            "first_name": "Alice",
            "last_name": "Smith",
            "created_at": "2024-06-03T10:30:45Z",
        },
        {
            "id": "id2",
            "email": "bob@nonprofit.org",
            "first_name": "Bob",
            "last_name": "Jones",
            "created_at": "2024-06-03T10:30:46Z",
        },
    ]

    response = client.get("/api/contacts")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 2
    assert len(data["contacts"]) == 2
