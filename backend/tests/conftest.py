"""Pytest configuration and fixtures for testing."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import create_engine, Session, SQLModel
from app.main import app
from app.database import get_db
import jwt
from datetime import datetime, timedelta
from app.config import config


# Test database (in-memory SQLite)
TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})


@pytest.fixture(name="db")
def db_fixture():
    """Create test database session.

    Yields:
        Session: Test database session.
    """
    SQLModel.metadata.create_all(test_engine)
    with Session(test_engine) as session:
        yield session
        session.rollback()


@pytest.fixture(name="client")
def client_fixture(db: Session):
    """Create test client with database dependency override.

    Args:
        db: Test database session.

    Yields:
        TestClient: FastAPI test client.
    """
    def get_test_db():
        yield db

    app.dependency_overrides[get_db] = get_test_db
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def create_test_token(user_id: str, expires_in_hours: int = 1) -> str:
    """Generate a valid JWT token for testing.

    Args:
        user_id: User ID to encode in token.
        expires_in_hours: Token expiration time in hours.

    Returns:
        str: Encoded JWT token.
    """
    payload = {
        "sub": user_id,
        "user_id": user_id,
        "exp": datetime.utcnow() + timedelta(hours=expires_in_hours),
        "iat": datetime.utcnow(),
    }
    token = jwt.encode(payload, config.BETTER_AUTH_SECRET, algorithm=config.JWT_ALGORITHM)
    return token


@pytest.fixture
def auth_headers():
    """Create authentication headers with valid JWT token.

    Returns:
        dict: Headers with Authorization Bearer token.
    """
    token = create_test_token("test-user-123")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers_user_a():
    """Create authentication headers for user A.

    Returns:
        dict: Headers with Authorization Bearer token for user A.
    """
    token = create_test_token("user-a")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers_user_b():
    """Create authentication headers for user B.

    Returns:
        dict: Headers with Authorization Bearer token for user B.
    """
    token = create_test_token("user-b")
    return {"Authorization": f"Bearer {token}"}
