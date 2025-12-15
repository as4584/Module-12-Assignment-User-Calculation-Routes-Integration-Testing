"""
Pytest Configuration and Fixtures

This module provides shared fixtures for both unit and integration tests.
It configures database connections and ensures proper test isolation.
"""

import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.models.user import User


@pytest.fixture(scope="session")
def database_url():
    """
    Get the database URL from environment variables.
    
    This fixture ensures that the database connection string
    is loaded from environment variables, never hardcoded.
    """
    return os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/testdb"
    )


@pytest.fixture(scope="session")
def engine(database_url):
    """
    Create a SQLAlchemy engine for the test database.
    
    This engine is shared across all tests in the session
    for performance, but transactions are rolled back between tests.
    """
    return create_engine(database_url, pool_pre_ping=True)


@pytest.fixture(scope="session")
def tables(engine):
    """
    Create all database tables before tests run.
    
    Tables are created once at the start of the test session
    and dropped at the end to ensure a clean state.
    """
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture(scope="function")
def db_session(engine, tables):
    """
    Create a database session for each test.
    
    Each test gets its own session with a transaction that
    is rolled back after the test completes. This ensures
    complete test isolation without affecting other tests.
    
    This approach is faster than recreating tables between tests
    while still maintaining isolation.
    """
    connection = engine.connect()
    transaction = connection.begin()
    
    Session = sessionmaker(bind=connection)
    session = Session()
    
    yield session
    
    # Rollback everything that happened in this test
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def clean_db(engine, tables):
    """
    Provides a completely clean database for each test.
    
    Unlike db_session which uses transactions, this fixture
    actually deletes all data from tables. Useful for tests
    that need to verify constraint violations.
    """
    connection = engine.connect()
    Session = sessionmaker(bind=connection)
    session = Session()
    
    # Clean up any existing data
    session.query(User).delete()
    session.commit()
    
    yield session
    
    # Clean up after test
    session.query(User).delete()
    session.commit()
    session.close()
    connection.close()
