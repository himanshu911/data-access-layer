# Data Access Layer Tutorial

A comprehensive tutorial demonstrating the evolution of a FastAPI application from a simple CRUD API to a sophisticated data access layer with caching, service layers, and proper architectural patterns.

## Overview

This project showcases the progressive development of a user management API through four distinct phases, each building upon the previous to demonstrate best practices in API development, data access patterns, and architectural design.

## Architecture

The final application implements a layered architecture:

- **API Layer** (`main.py`): FastAPI endpoints and dependency injection
- **Service Layer** (`services.py`): Business logic and orchestration
- **Repository Layer** (`repository.py`): Data access with Redis caching
- **Model Layer** (`models.py`): SQLModel entities
- **Schema Layer** (`schemas.py`): Pydantic validation schemas
- **Client Layer** (`clients.py`): External service integrations

## Features

- **User Management**: Create, read, and list users with validation
- **Redis Caching**: Intelligent caching with cache invalidation strategies
- **Database**: SQLite with async SQLAlchemy/SQLModel
- **Logging**: Structured logging with contextual information
- **Testing**: Comprehensive test suite with async support
- **Docker Support**: Multi-service setup with Docker Compose

## Tutorial Phases

### Phase 1: Basic CRUD
- Simple FastAPI application
- Direct database access
- Basic user operations

### Phase 2: Schema Validation
- Input/output validation with Pydantic schemas
- Separation of concerns between models and schemas

### Phase 3: Repository Pattern
- Data access abstraction
- Centralized query logic
- Error handling improvements

### Phase 4: Service Layer & Caching
- Business logic separation
- Redis integration for caching
- External service clients (email)
- Advanced caching strategies with versioning

## Tech Stack

- **Framework**: FastAPI
- **Database**: SQLite with aiosqlite
- **ORM**: SQLModel (SQLAlchemy + Pydantic)
- **Cache**: Redis
- **Testing**: pytest with pytest-asyncio
- **Containerization**: Docker & Docker Compose

## Getting Started

### Prerequisites

- Python 3.12+
- Docker & Docker Compose (optional)
- Conda (optional, for environment management)

### Environment Setup

Using conda:
```bash
conda env create -f environment.yml
conda activate dal-tutorial
```

Using pip:
```bash
pip install fastapi uvicorn sqlmodel sqlalchemy aiosqlite pytest pytest-asyncio fakeredis python-dotenv redis[async]
```

### Running with Docker

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`

### Running Locally

```bash
# Start Redis (if running locally)
redis-server

# Set environment variables
export DATABASE_URL="sqlite+aiosqlite:///test.db"
export REDIS_HOST="localhost"
export REDIS_PORT="6379"
export REDIS_DB="0"

# Run the application
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

- `POST /users` - Create a new user
- `GET /users/{user_id}` - Retrieve a user by ID
- `GET /users` - List users with pagination (`?skip=0&limit=10`)

### Example Usage

```bash
# Create a user
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "name": "John Doe"}'

# Get a user
curl "http://localhost:8000/users/1"

# List users
curl "http://localhost:8000/users?skip=0&limit=10"
```

## Testing

```bash
pytest tests/
```

## Key Learning Points

1. **Progressive Architecture**: How to evolve from simple to complex architectures
2. **Caching Strategies**: Implementing efficient caching with invalidation
3. **Dependency Injection**: Using FastAPI's DI system for clean code
4. **Async Patterns**: Proper async/await usage throughout the stack
5. **Error Handling**: Custom exceptions and centralized error handling
6. **Testing**: Testing async applications with proper fixtures

## Project Structure

```
├── app/
│   ├── main.py          # FastAPI application and endpoints
│   ├── models.py        # SQLModel entities
│   ├── schemas.py       # Pydantic schemas
│   ├── repository.py    # Data access layer with caching
│   ├── services.py      # Business logic layer
│   ├── clients.py       # External service clients
│   ├── db.py           # Database configuration
│   └── errors.py       # Custom exceptions
├── tutorials/           # Phase-by-phase tutorial code
│   ├── phase1/         # Basic CRUD
│   ├── phase2/         # Schema validation
│   ├── phase3/         # Repository pattern
│   └── phase4/         # Service layer & caching
├── tests/              # Test suite
├── docker-compose.yml  # Multi-service setup
├── Dockerfile         # Application container
└── environment.yml    # Conda environment
```

## Advanced Features

- **Intelligent Caching**: User-level and list-level caching with version-based invalidation
- **Structured Logging**: Contextual logging with user IDs and operations
- **Async Everything**: Fully async from API to database
- **Clean Architecture**: Proper separation of concerns across layers
- **Type Safety**: Full type hints throughout the application

## Contributing

This is a tutorial project. Feel free to experiment with the code and extend it with additional features like authentication, user updates, or more sophisticated caching strategies.
