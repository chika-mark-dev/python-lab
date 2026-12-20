import pytest # type: ignore
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.database import Base, get_db
from main import app


SQLALCHEMY_DATABASE_URL = "sqlite://"

#Concurrency DataBase
CONCURRENCY_DATABASE_URL = "sqlite:///./concurrency_test.db"

concurrency_engine = create_engine(
    CONCURRENCY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

ConcurrencySessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=concurrency_engine
)
Base.metadata.create_all(bind=concurrency_engine)

def override_concurrency_db():
    db = ConcurrencySessionLocal()
    try:
        yield db
    finally:
        db.close()
        
@pytest.fixture
def concurrency_client():
    app.dependency_overrides[get_db] = override_concurrency_db

    with TestClient(app) as test_client:
        yield test_client

    with concurrency_engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())

    app.dependency_overrides[get_db] = override_get_db
    with concurrency_engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
        

#Test DataBAse

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=test_engine
)

Base.metadata.create_all(bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    # Each test gets a client.
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def clean_database():
    # Run before each test.
    with test_engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())

    yield
    with test_engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())

@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()