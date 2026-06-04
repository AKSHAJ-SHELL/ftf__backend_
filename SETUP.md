# Setup and Deployment Guide

## Local Development Setup

### Step 1: Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Or use the setup script
bash setup.sh
```

### Step 2: Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit with your credentials
# SUPABASE_URL: https://your-project.supabase.co
# SUPABASE_KEY: your-public-anon-key
# RESEND_API_KEY: re_xxxxxxxxxxxxx
```

### Step 3: Set Up Supabase Database

1. Go to https://supabase.com and create a project
2. Navigate to SQL Editor
3. Run this SQL:

```sql
CREATE TABLE contacts (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  first_name TEXT NOT NULL,
  last_name TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX idx_contacts_email ON contacts(email);
CREATE INDEX idx_contacts_created_at ON contacts(created_at DESC);

-- Enable RLS (optional but recommended)
ALTER TABLE contacts ENABLE ROW LEVEL SECURITY;

-- Public read/write policy (for demo - use more restrictive in production)
CREATE POLICY "Enable read/write for all" ON contacts
  FOR ALL USING (true)
  WITH CHECK (true);
```

### Step 4: Set Up Resend

1. Go to https://resend.com and sign up
2. Create an API key at https://resend.com/api-keys
3. Add it to your `.env` file as `RESEND_API_KEY`

### Step 5: Run the Application

```bash
# Development (with reload)
uvicorn main:app --reload

# Or using Python directly
python main.py

# Production
uvicorn main:app --host 0.0.0.0 --port 8000
```

Visit http://localhost:8000/docs for interactive API documentation.

---

## Docker Deployment

### Single Container

```bash
# Build image
docker build -t nonprofit-backend .

# Run container
docker run -p 8000:8000 \
  -e SUPABASE_URL=https://your-project.supabase.co \
  -e SUPABASE_KEY=your-key \
  -e RESEND_API_KEY=re_xxxxx \
  nonprofit-backend
```

### Docker Compose (Development)

```bash
# Start
docker-compose up

# Rebuild
docker-compose up --build

# Stop
docker-compose down
```

---

## Cloud Deployment

### Heroku

```bash
# Install Heroku CLI
# Then:

heroku create your-app-name
git push heroku main

# Set environment variables
heroku config:set SUPABASE_URL=https://...
heroku config:set SUPABASE_KEY=...
heroku config:set RESEND_API_KEY=re_...

# View logs
heroku logs --tail
```

### Railway

```bash
# Install Railway CLI
railway login

# Deploy from project root
railway up

# Set variables in dashboard
```

### Render

```bash
# Connect GitHub repo at https://render.com
# Set environment variables in service settings
# Deploy automatically on push
```

### AWS Lambda

Install Mangum adapter:

```bash
pip install mangum
```

Create `handler.py`:

```python
from mangum import Mangum
from main import app

handler = Mangum(app)
```

Deploy using AWS SAM or Serverless Framework.

---

## Testing

### Run All Tests

```bash
pytest -v
```

### Run Specific Test

```bash
pytest test_contacts.py::test_health_check -v
```

### With Coverage

```bash
pytest --cov=. --cov-report=html
open htmlcov/index.html
```

### Mocking in Tests

```python
from unittest.mock import patch, AsyncMock

@patch("database.create_contact", new_callable=AsyncMock)
def test_example(mock_create):
    mock_create.return_value = {"id": "123", "email": "test@example.com"}
    # Your test code
```

---

## Code Quality

### Formatting

```bash
black *.py
```

### Linting

```bash
ruff check .
ruff check . --fix  # Auto-fix issues
```

### Type Checking

```bash
pip install mypy
mypy *.py
```

---

## Development Utilities

### Test Supabase Connection

```bash
python dev_utils.py test-supabase
```

### Test Resend Integration

```bash
python dev_utils.py test-resend
```

### Create Sample Contacts

```bash
python dev_utils.py sample-contacts
```

### List All Contacts

```bash
python dev_utils.py list-contacts
```

---

## Troubleshooting

### Issue: "Connection refused" on startup

**Solution**: 
- Ensure Supabase project is active
- Verify network connectivity
- Check firewall settings

```bash
# Test connection
python dev_utils.py test-supabase
```

### Issue: "Email sending failed"

**Solution**:
- Verify RESEND_API_KEY is correct
- Ensure Resend account is verified
- Check email format in database

```bash
python dev_utils.py test-resend
```

### Issue: "Duplicate email" errors

**Solution**:
- This is expected behavior - emails are unique
- Create test contacts with different emails
- Use the Supabase dashboard to clear old test data

```bash
# List contacts to see duplicates
python dev_utils.py list-contacts
```

### Issue: 400 Bad Request on POST /api/contacts

**Solution**:
- Verify JSON format is correct
- Check all required fields are provided
- Ensure email is valid format

Example (correct):
```json
{
  "email": "user@nonprofit.org",
  "first_name": "John",
  "last_name": "Doe"
}
```

### Issue: Environment variables not loading

**Solution**:
- Ensure `.env` file exists in project root
- Verify no syntax errors in `.env`
- Restart the application after changing `.env`

```bash
# Debug: Print loaded config
python -c "from config import settings; print(settings)"
```

---

## Performance Optimization

### Database Query Optimization

```sql
-- Indexes are already created in setup
-- For large datasets, consider:
CREATE INDEX idx_contacts_email_lower ON contacts(LOWER(email));
```

### Rate Limiting (Optional)

To add rate limiting, install:

```bash
pip install slowapi
```

Add to main.py:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/contacts")
@limiter.limit("10/minute")
async def add_contact(request: Request, contact: ContactCreate):
    # Your code
```

### Caching (Optional)

```bash
pip install aioredis
```

Add caching for GET endpoints.

---

## Security Best Practices

### Environment Variables

✅ DO:
- Store secrets in `.env` (gitignored)
- Use environment variables in production
- Rotate API keys regularly

❌ DON'T:
- Commit `.env` to Git
- Hardcode credentials in code
- Log sensitive data

### Input Validation

✅ Already handled by Pydantic:
- Email format validation
- Required field validation
- Type checking

### Error Handling

✅ DO:
- Return generic error messages to clients
- Log detailed errors server-side
- Catch and handle all exceptions

### CORS

Adjust `allow_origins` in production:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdomain.com",
        "https://www.yourdomain.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Monitoring and Logging

### View Logs Locally

```bash
# Logs are printed to console
# For file logging, add:

import logging
logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Production Monitoring

Use services like:
- **Sentry** - Error tracking
- **New Relic** - Application monitoring
- **DataDog** - Infrastructure monitoring
- **CloudWatch** (AWS) - Logs and metrics

Install Sentry:

```bash
pip install sentry-sdk

import sentry_sdk
sentry_sdk.init(dsn="https://...", traces_sample_rate=1.0)
```

---

## Next Steps

1. ✅ Set up Supabase and Resend accounts
2. ✅ Configure `.env` with credentials
3. ✅ Create database table
4. ✅ Run application locally
5. ✅ Test endpoints at http://localhost:8000/docs
6. ✅ Deploy to cloud provider
7. ✅ Set up monitoring and logs
8. ✅ Create CI/CD pipeline (GitHub Actions, etc.)

---

## Support & Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com
- **Supabase Docs**: https://supabase.com/docs
- **Resend Docs**: https://resend.com/docs
- **Pydantic Docs**: https://docs.pydantic.dev
