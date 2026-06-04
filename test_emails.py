"""Tests for email sending endpoint."""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from main import app

client = TestClient(app)


@patch("database.get_all_contacts", new_callable=AsyncMock)
@patch("email_service.send_bulk_emails", new_callable=AsyncMock)
def test_send_email_success(mock_send_bulk, mock_get_contacts):
    """Test successful email sending."""
    mock_get_contacts.return_value = [
        {
            "id": "id1",
            "email": "alice@nonprofit.org",
            "first_name": "Alice",
            "last_name": "Smith",
        },
        {
            "id": "id2",
            "email": "bob@nonprofit.org",
            "first_name": "Bob",
            "last_name": "Jones",
        },
    ]

    mock_send_bulk.return_value = {
        "sent_count": 2,
        "failed_count": 0,
        "total": 2,
        "failed_emails": [],
        "message_ids": ["id1", "id2"],
    }

    response = client.post(
        "/api/send-email",
        json={
            "subject": "Hello {first_name}!",
            "body_template": "Hi {first_name}, Thank you for your support!",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["recipients_count"] == 2


@patch("database.get_all_contacts", new_callable=AsyncMock)
def test_send_email_no_contacts(mock_get_contacts):
    """Test sending email with no contacts."""
    mock_get_contacts.return_value = []

    response = client.post(
        "/api/send-email",
        json={
            "subject": "Hello {first_name}!",
            "body_template": "Hi {first_name}, Thank you!",
        },
    )

    assert response.status_code == 400
    assert "No contacts found" in response.json()["detail"]


@patch("database.get_all_contacts", new_callable=AsyncMock)
@patch("email_service.send_bulk_emails", new_callable=AsyncMock)
def test_send_email_partial_failure(mock_send_bulk, mock_get_contacts):
    """Test email sending with partial failures."""
    mock_get_contacts.return_value = [
        {"id": "id1", "email": "alice@nonprofit.org", "first_name": "Alice"},
        {"id": "id2", "email": "invalid", "first_name": "Bob"},
    ]

    mock_send_bulk.return_value = {
        "sent_count": 1,
        "failed_count": 1,
        "total": 2,
        "failed_emails": [{"email": "invalid", "error": "Invalid email format"}],
        "message_ids": ["id1"],
    }

    response = client.post(
        "/api/send-email",
        json={
            "subject": "Hello {first_name}!",
            "body_template": "Hi {first_name}, Thank you!",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "partial"
    assert data["recipients_count"] == 1
