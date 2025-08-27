import os
import pytest
from sqlalchemy import text


def test_database_connection_basic(db_session):
    """
    Test that connects to the database, asserts the connection worked, and finishes.
    This follows the Testcontainers guide pattern for basic connection testing.
    """
    # Execute a simple query to test the connection
    result = db_session.execute(text("SELECT 1 as test_value"))
    row = result.fetchone()
    
    # Assert that the connection worked and we got the expected result
    assert row is not None
    assert row.test_value == 1


def test_database_connection_detailed(db_session):
    """
    More comprehensive database connection test with version verification.
    """
    # Test basic connectivity
    result = db_session.execute(text("SELECT 1"))
    assert result.fetchone()[0] == 1
    
    # Verify we're connected to PostgreSQL
    version_result = db_session.execute(text("SELECT version()"))
    version_row = version_result.fetchone()
    
    assert version_row is not None
    assert "PostgreSQL" in version_row[0]
    
    # Verify environment variables are set correctly
    assert os.getenv("DB_HOST") is not None
    assert os.getenv("DB_PORT") is not None
    assert os.getenv("DB_USERNAME") is not None
    assert os.getenv("DB_PASSWORD") is not None
    assert os.getenv("DB_NAME") is not None


def test_database_table_operations(db_session):
    """
    Test database operations following the Testcontainers guide pattern.
    Tests table creation, insertion, and querying.
    """
    # Create a test table
    db_session.execute(text("""
        CREATE TABLE IF NOT EXISTS test_customers (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) NOT NULL UNIQUE
        )
    """))
    
    # Insert test data
    db_session.execute(text("""
        INSERT INTO test_customers (name, email) 
        VALUES ('John Doe', 'john@example.com')
    """))
    
    # Query the data back
    result = db_session.execute(text("""
        SELECT name, email FROM test_customers 
        WHERE email = 'john@example.com'
    """))
    row = result.fetchone()
    
    # Assert the data was inserted and retrieved correctly
    assert row is not None
    assert row.name == 'John Doe'
    assert row.email == 'john@example.com'
    
    # Clean up the test table
    db_session.execute(text("DROP TABLE test_customers"))


def test_database_transaction_rollback(db_session):
    """
    Test that database transactions and rollbacks work properly.
    """
    # Create a temporary table for this test
    db_session.execute(text("""
        CREATE TEMPORARY TABLE temp_test (
            id SERIAL PRIMARY KEY,
            value TEXT
        )
    """))
    
    # Insert initial data
    db_session.execute(text("INSERT INTO temp_test (value) VALUES ('initial')"))
    db_session.commit()
    
    # Start a transaction that we'll rollback
    try:
        db_session.execute(text("INSERT INTO temp_test (value) VALUES ('rollback_me')"))
        db_session.rollback()
    except Exception:
        db_session.rollback()
    
    # Verify only the initial data exists
    result = db_session.execute(text("SELECT COUNT(*) FROM temp_test"))
    count = result.fetchone()[0]
    assert count == 1
    
    # Verify the content
    result = db_session.execute(text("SELECT value FROM temp_test"))
    row = result.fetchone()
    assert row.value == 'initial'
