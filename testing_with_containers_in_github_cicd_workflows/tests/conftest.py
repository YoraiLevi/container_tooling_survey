import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from testcontainers.postgres import PostgresContainer

@pytest.fixture(scope="session")
def postgres_container():
    """
    Setup PostgreSQL container for the entire test session using context manager.
    """
    with PostgresContainer("postgres:16.4", driver="psycopg") as postgres:
        # Set environment variables for database connection
        os.environ["DB_HOST"] = postgres.get_container_host_ip()
        os.environ["DB_PORT"] = str(postgres.get_exposed_port(5432))
        os.environ["DB_USERNAME"] = postgres.username
        os.environ["DB_PASSWORD"] = postgres.password
        os.environ["DB_NAME"] = postgres.dbname
        os.environ["DB_CONN"] = postgres.get_connection_url()
        yield postgres


@pytest.fixture(scope="session")
def db_engine(postgres_container):
    """
    Create SQLAlchemy engine using the container connection URL.
    Depends on postgres_container to ensure container is started first.
    """
    connection_url = postgres_container.get_connection_url()

    engine = create_engine(connection_url, future=True)
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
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
