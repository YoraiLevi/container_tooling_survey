import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from testcontainers.postgres import PostgresContainer

@pytest.fixture(scope="module")
def postgres_container():
    """
    Setup PostgreSQL container for the entire test module using context manager.
    """
    with PostgresContainer("postgres:16.4") as postgres:
        # Set environment variables for database connection
        os.environ["DB_HOST"] = postgres.get_container_host_ip()
        os.environ["DB_PORT"] = str(postgres.get_exposed_port(5432))
        os.environ["DB_USERNAME"] = postgres.username
        os.environ["DB_PASSWORD"] = postgres.password
        os.environ["DB_NAME"] = postgres.dbname
        os.environ["DB_CONN"] = postgres.get_connection_url()
        yield postgres

@pytest.fixture(scope="module")
def db_engine(postgres_container):
    """
    Create SQLAlchemy engine using the container connection URL.
    Depends on postgres_container to ensure container is started first.
    Uses psycopg (version 3) dialect.
    """
    # Get the connection URL and replace the dialect to use psycopg instead of psycopg2
    connection_url = postgres_container.get_connection_url()
    connection_url = connection_url.replace("postgresql+psycopg2://", "postgresql+psycopg://")
    
    engine = create_engine(connection_url, future=True)
    yield engine
    engine.dispose()

@pytest.fixture
def db_session(db_engine):
    """
    Create a database session for individual tests.
    """
    Session = sessionmaker(bind=db_engine, future=True)
    session = Session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
