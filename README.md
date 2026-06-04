# Nonprofit Backend API

A lightweight, high-performance FastAPI backend for nonprofit contact management and personalized email campaigns.

## Features

✨ **Fast & Minimal** - Built with FastAPI and async/await for high performance
📧 **Personalized Emails** - Send templated emails with dynamic name injection via Resend
💾 **Supabase Integration** - Direct Supabase SDK integration for data management
🔒 **Type-Safe** - Full Pydantic v2 validation for all requests/responses
⚡ **Production-Ready** - Comprehensive error handling and logging

## Quick Start

### Prerequisites

- Python 3.10+
- A Supabase project (free tier available at https://supabase.com)
- A Resend account (free tier available at https://resend.com)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repo>
   cd ftf__backend
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your credentials:
   ```env
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your-public-anon-key
   RESEND_API_KEY=re_xxxxxxxxxxxxx
   DEBUG=False
   PORT=8000
   ```

### Database Setup (Supabase)

1. Go to your Supabase project dashboard
2. Navigate to **SQL Editor**
3. Create a new query and run this SQL:

```sql
CREATE TABLE contacts (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  first_name TEXT NOT NULL,
  last_name TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_contacts_email ON contacts(email);
CREATE INDEX idx_contacts_created_at ON contacts(created_at DESC);
```

### Running the Application

```bash
# Start the development server
uvicorn main:app --reload

# Or using Python directly
python main.py
```

The API will be available at `http://localhost:8000`

**Interactive API Documentation**: Visit `http://localhost:8000/docs` (Swagger UI)

## API Endpoints

### Health Check
```http
GET /health
```

Returns service status.

### Create Contact
```http
POST /api/contacts
Content-Type: application/json

{
  "email": "alice@nonprofit.org",
  "first_name": "Alice",
  "last_name": "Smith"
}
```

**Response (201 Created)**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "alice@nonprofit.org",
  "first_name": "Alice",
  "last_name": "Smith",
  "created_at": "2024-06-03T10:30:45Z"
}
```

**Error Handling**:
- `400 Bad Request`: Duplicate email or validation error
- `500 Internal Server Error`: Database error

### List Contacts
```http
GET /api/contacts
```

**Response (200 OK)**:
```json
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
```

### Send Personalized Email
```http
POST /api/send-email
Content-Type: application/json

{
  "subject": "Hello {first_name}!",
  "body_template": "Hi {first_name},\n\nThank you for your support!\n\nBest regards"
}
```

**Response (200 OK)**:
```json
{
  "status": "success",
  "message": "Sent to 2 of 2 contacts",
  "recipients_count": 2
}
```

**Features**:
- Personalizes emails with `{first_name}` placeholder
- Sends to all contacts in database
- Returns summary of sent/failed emails
- Handles failures gracefully

**Error Handling**:
- `400 Bad Request`: No contacts in database
- `500 Internal Server Error`: Email service error

## Project Structure

```
ftf__backend/
├── main.py                # FastAPI application & routes
├── config.py              # Configuration management
├── schemas.py             # Pydantic models for validation
├── database.py            # Supabase database operations
├── email_service.py       # Resend email integration
├── test_contacts.py       # Contact endpoint tests
├── test_emails.py         # Email endpoint tests
├── requirements.txt       # Production dependencies
├── requirements-dev.txt   # Development dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Code Quality

### Linting
```bash
ruff check .
```

### Code Formatting
```bash
black *.py
```

### Testing
```bash
# Run all tests
pytest -v

# Run specific test
pytest test_contacts.py::test_health_check -v

# Run with coverage
pytest --cov=. --cov-report=html
```

## Error Handling

All endpoints return structured JSON error responses:

```json
{
  "error": "Validation Error",
  "detail": "Email already exists"
}
```

### HTTP Status Codes
- `200 OK` - Request succeeded
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid input or business logic violation
- `500 Internal Server Error` - Server-side error

## Configuration

All configuration is managed via environment variables:

| Variable | Required | Description |
|----------|----------|-------------|
| `SUPABASE_URL` | Yes | Your Supabase project URL |
| `SUPABASE_KEY` | Yes | Your Supabase public anon key |
| `RESEND_API_KEY` | Yes | Your Resend API key |
| `DEBUG` | No | Enable debug mode (default: False) |
| `PORT` | No | Server port (default: 8000) |
| `HOST` | No | Server host (default: 0.0.0.0) |

## Security Considerations

- **Never commit `.env` files** - Use `.env.example` as template
- **Rotate API keys regularly** - Store in secure environment
- **Validate all inputs** - Pydantic handles validation automatically
- **CORS enabled** - Adjust `allow_origins` for production
- **Error messages** - Generic messages returned to clients

## Logging

Structured logging is configured automatically:

```python
import logging
logger = logging.getLogger(__name__)
logger.info(f"Contact created: {email}")
logger.error(f"Error sending email: {error}")
```

All logs include timestamps and log levels.

## Async Design

All database and email operations use Python's async/await for non-blocking I/O:

```python
async def create_contact(email: str, first_name: str, last_name: str = None):
    response = supabase.table("contacts").insert(...).execute()
    return response.data[0]
```

## Performance

- **FastAPI** - ASGI framework, ~10x faster than Flask
- **Async/Await** - Non-blocking I/O for database and API calls
- **Pydantic** - Fast validation and serialization (v2)
- **Uvicorn** - Production-grade ASGI server

## Deployment

### Docker
```bash
docker build -t nonprofit-backend .
docker run -p 8000:8000 --env-file .env nonprofit-backend
```

### Heroku
```bash
heroku create your-app-name
git push heroku main
heroku config:set SUPABASE_URL=... SUPABASE_KEY=... RESEND_API_KEY=...
```

### AWS Lambda (with Mangum)
```bash
pip install mangum
# Deploy handler.py with Mangum wrapper
```

## Troubleshooting

### "Invalid Supabase credentials"
- Check `SUPABASE_URL` and `SUPABASE_KEY` in `.env`
- Ensure credentials have database access

### "Email sending failed"
- Verify `RESEND_API_KEY` is valid
- Check email format in contact records
- Ensure Resend account is verified

### "Connection refused"
- Ensure Supabase is accessible
- Check network connectivity
- Verify firewall rules

## Contributing

1. Create feature branch
2. Make changes and test: `pytest -v`
3. Format code: `black *.py`
4. Lint: `ruff check .`
5. Submit pull request

## License

MIT

## Support

For issues or questions:
1. Check the API docs at `/docs` (Swagger UI)
2. Review error messages carefully
3. Check logs for detailed error info
4. File an issue with reproduction steps
