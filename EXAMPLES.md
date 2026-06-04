"""
API Usage Examples

Copy and run these examples to test the API.
"""

# ============================================================================
# 1. CREATE A NEW CONTACT
# ============================================================================

# cURL
curl -X POST http://localhost:8000/api/contacts \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@nonprofit.org",
    "first_name": "Alice",
    "last_name": "Smith"
  }'

# Python (using requests)
import requests

url = "http://localhost:8000/api/contacts"
data = {
    "email": "alice@nonprofit.org",
    "first_name": "Alice",
    "last_name": "Smith"
}
response = requests.post(url, json=data)
print(response.json())

# JavaScript (fetch)
fetch('http://localhost:8000/api/contacts', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    email: 'alice@nonprofit.org',
    first_name: 'Alice',
    last_name: 'Smith'
  })
})
.then(r => r.json())
.then(data => console.log(data))


# ============================================================================
# 2. LIST ALL CONTACTS
# ============================================================================

# cURL
curl http://localhost:8000/api/contacts

# Python
import requests
response = requests.get("http://localhost:8000/api/contacts")
print(response.json())

# JavaScript
fetch('http://localhost:8000/api/contacts')
  .then(r => r.json())
  .then(data => console.log(data))


# ============================================================================
# 3. SEND PERSONALIZED EMAIL TO ALL CONTACTS
# ============================================================================

# cURL
curl -X POST http://localhost:8000/api/send-email \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Hello {first_name}! 👋",
    "body_template": "Hi {first_name},\n\nThank you for your support of our nonprofit!\n\nWe appreciate your generosity.\n\nBest regards,\nThe Team"
  }'

# Python
import requests

url = "http://localhost:8000/api/send-email"
data = {
    "subject": "Hello {first_name}! 👋",
    "body_template": "Hi {first_name},\n\nThank you for your support!\n\nBest regards"
}
response = requests.post(url, json=data)
print(response.json())

# JavaScript
fetch('http://localhost:8000/api/send-email', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    subject: 'Hello {first_name}! 👋',
    body_template: 'Hi {first_name},\n\nThank you for your support!\n\nBest regards'
  })
})
.then(r => r.json())
.then(data => console.log(data))


# ============================================================================
# 4. HEALTH CHECK
# ============================================================================

# cURL
curl http://localhost:8000/health

# Python
import requests
response = requests.get("http://localhost:8000/health")
print(response.json())


# ============================================================================
# EXPECTED RESPONSES
# ============================================================================

# Create Contact (201 Created)
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "alice@nonprofit.org",
  "first_name": "Alice",
  "last_name": "Smith",
  "created_at": "2024-06-03T10:30:45Z"
}

# List Contacts (200 OK)
{
  "contacts": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "alice@nonprofit.org",
      "first_name": "Alice",
      "last_name": "Smith",
      "created_at": "2024-06-03T10:30:45Z"
    }
  ],
  "count": 1
}

# Send Email (200 OK)
{
  "status": "success",
  "message": "Sent to 1 of 1 contacts",
  "recipients_count": 1
}

# Health Check (200 OK)
{
  "status": "ok",
  "message": "Service is running"
}


# ============================================================================
# ERROR RESPONSES
# ============================================================================

# Duplicate Email (400 Bad Request)
{
  "detail": "Contact with this email already exists"
}

# No Contacts (400 Bad Request)
{
  "detail": "No contacts found in database"
}

# Internal Server Error (500)
{
  "detail": "Failed to create contact"
}
