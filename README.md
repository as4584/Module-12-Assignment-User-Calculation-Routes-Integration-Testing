# Secure User Management API

A production-ready FastAPI application demonstrating secure user management with SQLAlchemy ORM, PostgreSQL, and proper password hashing.

## 🔒 Security Features

- **Password Hashing**: Uses bcrypt with 12 rounds (OWASP recommended minimum)
- **No Plain Text Passwords**: Passwords are hashed before storage and never logged
- **Database Constraints**: Uniqueness enforced at database level, not just application
- **Pydantic Validation**: Email format and field constraints validated automatically
- **Schema Separation**: UserRead schema explicitly excludes password_hash

## 📁 Project Structure

```
app/
├── main.py                 # FastAPI application entry point
├── db/
│   ├── base.py            # SQLAlchemy declarative base
│   ├── session.py         # Database session configuration
│   └── models/
│       └── user.py        # User ORM model
├── schemas/
│   └── user.py            # Pydantic schemas (UserCreate, UserRead)
├── security/
│   └── password.py        # Password hashing utilities
└── __init__.py

tests/
├── unit/
│   ├── test_password.py   # Password hashing tests
│   └── test_schemas.py    # Pydantic schema tests
├── integration/
│   └── test_users_db.py   # PostgreSQL integration tests
└── conftest.py            # Pytest fixtures

.github/workflows/
└── ci.yml                 # GitHub Actions CI/CD pipeline

Dockerfile                 # Production Docker image
README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL
- Docker (optional, for containerized deployment)

### Local Development

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd module10IS218
   ```

2. **Create virtual environment**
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
   # Edit .env with your database credentials
   ```

5. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

6. **Access the API**
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## 🧪 Running Tests

### Prerequisites for Testing

Start a PostgreSQL database for integration tests:

```bash
# Using Docker
docker run --name test-postgres -p 5432:5432 \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=testdb \
  -d postgres:15-alpine
```

### Run Tests

```bash
# Run all tests
pytest -v

# Run unit tests only (no database required)
pytest tests/unit/ -v

# Run integration tests only (requires PostgreSQL)
pytest tests/integration/ -v

# Run with coverage report
pytest --cov=app --cov-report=term-missing -v
```

## 🐳 Docker Deployment

### Build and Run Locally

```bash
# Build the image
docker build -t fastapi-user-management .

# Run the container
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pass@host:5432/dbname \
  fastapi-user-management
```

### Docker Hub

The CI/CD pipeline automatically pushes images to Docker Hub on successful builds.

**Docker Hub Repository**: `[YOUR_DOCKERHUB_USERNAME]/fastapi-user-management`

<!-- 
TODO: Add screenshot of Docker Hub repository here
![Docker Hub Image](screenshots/dockerhub-image.png)
-->

To pull and run the image:

```bash
docker pull [YOUR_DOCKERHUB_USERNAME]/fastapi-user-management:latest
docker run -p 8000:8000 \
  -e DATABASE_URL=<your-database-url> \
  [YOUR_DOCKERHUB_USERNAME]/fastapi-user-management:latest
```

## 🔄 CI/CD Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) automates:

1. **Testing**: Runs all unit and integration tests with PostgreSQL service container
2. **Coverage**: Generates and uploads code coverage reports
3. **Security Scan**: Runs Bandit and Safety checks (optional)
4. **Docker Build**: Builds production Docker image
5. **Docker Push**: Pushes to Docker Hub (only on main branch, after tests pass)

### Required GitHub Secrets

Configure these secrets in your repository settings:

| Secret | Description |
|--------|-------------|
| `DOCKERHUB_USERNAME` | Your Docker Hub username |
| `DOCKERHUB_TOKEN` | Docker Hub access token (not password) |

### Workflow Diagram

```
Push/PR → Tests → (Pass) → Build Docker Image → Push to Docker Hub
              ↓
           (Fail) → Pipeline Stops ❌
```

<!-- 
TODO: Add screenshot of successful GitHub Actions run here
![CI/CD Success](screenshots/github-actions-success.png)
-->

## 📋 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| POST | `/users/` | Create a new user |
| GET | `/users/{id}` | Get user by ID |
| GET | `/users/` | List all users |

### Example: Create User

```bash
curl -X POST "http://localhost:8000/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'
```

Response:
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "created_at": "2024-01-15T10:30:00Z"
}
```

Note: The `password_hash` is **never** included in API responses.

## 📝 Submission Screenshots

For grading purposes, include the following screenshots:

### 1. Successful GitHub Actions Run
<!-- Add screenshot showing all green checkmarks in the workflow -->
![GitHub Actions Success](screenshots/github-actions-success.png)

### 2. Docker Hub Image
<!-- Add screenshot showing the image in Docker Hub -->
![Docker Hub Repository](screenshots/dockerhub-repository.png)

## 📄 License

This project is for educational purposes as part of IS218 coursework.

## 👤 Author

[Your Name]
[Your Email]
# Update to trigger CI/CD pipeline
