
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app
from src.database import Base
from src.api.v1.customers import get_db

# Create an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_integration.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create the tables in the test database
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture(scope="function", autouse=True)
def cleanup_db():
    # Before each test, clear all data from tables
    for table in reversed(Base.metadata.sorted_tables):
        with engine.connect() as conn:
            conn.execute(table.delete())
            conn.commit()
    yield


def test_create_and_get_customer(client):
    # 1. Create a new customer
    customer_data = {
        "company_name": "Integration Test Corp",
        "contact_person": "Jane Doe",
        "email": "jane.doe@integration.com",
        "phone": "123-456-7890"
    }
    response = client.post("/api/v1/customers/", json=customer_data)
    assert response.status_code == 201
    created_customer = response.json()
    assert created_customer["company_name"] == customer_data["company_name"]
    assert created_customer["email"] == customer_data["email"]
    customer_id = created_customer["id"]

    # 2. Get the customer by ID
    response = client.get(f"/api/v1/customers/{customer_id}")
    assert response.status_code == 200
    retrieved_customer = response.json()
    assert retrieved_customer["id"] == customer_id
    assert retrieved_customer["company_name"] == customer_data["company_name"]

def test_list_customers(client):
    # Create a couple of customers
    client.post("/api/v1/customers/", json={"company_name": "Company A", "contact_person": "Person A", "email": "a@test.com"})
    client.post("/api/v1/customers/", json={"company_name": "Company B", "contact_person": "Person B", "email": "b@test.com"})

    # List all customers
    response = client.get("/api/v1/customers/")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2

def test_update_customer(client):
    # Create a customer
    customer_data = {"company_name": "Updatable Inc", "contact_person": "Update Me", "email": "update@test.com"}
    response = client.post("/api/v1/customers/", json=customer_data)
    customer_id = response.json()["id"]

    # Update the customer
    update_data = {"contact_person": "Updated Name", "phone": "999-999-9999"}
    response = client.put(f"/api/v1/customers/{customer_id}", json=update_data)
    assert response.status_code == 200
    updated_customer = response.json()
    assert updated_customer["contact_person"] == "Updated Name"
    assert updated_customer["phone"] == "999-999-9999"

def test_archive_customer(client):
    # Create a customer
    customer_data = {"company_name": "Archivable LLC", "contact_person": "Archive Me", "email": "archive@test.com"}
    response = client.post("/api/v1/customers/", json=customer_data)
    customer_id = response.json()["id"]

    # Archive the customer
    response = client.delete(f"/api/v1/customers/{customer_id}")
    assert response.status_code == 204

    # Verify the customer's status is 'archived'
    response = client.get(f"/api/v1/customers/{customer_id}")
    assert response.status_code == 200
    archived_customer = response.json()
    assert archived_customer["status"] == "archived"

def test_create_customer_duplicate_email(client):
    customer_data = {"company_name": "Unique Email Ltd", "contact_person": "First User", "email": "duplicate@test.com"}
    client.post("/api/v1/customers/", json=customer_data)

    # Try to create another customer with the same email
    duplicate_data = {"company_name": "Another Company", "contact_person": "Second User", "email": "duplicate@test.com"}
    response = client.post("/api/v1/customers/", json=duplicate_data)
    assert response.status_code == 409

def test_customer_search_and_filter(client):
    client.post("/api/v1/customers/", json={"company_name": "Alpha Services", "contact_person": "Adam Alpha", "email": "adam@alpha.com", "city": "Alphaville", "status": "active"})
    client.post("/api/v1/customers/", json={"company_name": "Beta Tech", "contact_person": "Betty Beta", "email": "betty@beta.com", "city": "Betatown", "status": "active"})
    gamma_response = client.post("/api/v1/customers/", json={"company_name": "Gamma Solutions", "contact_person": "Gary Gamma", "email": "gary@gamma.com", "city": "Gammaburg"})
    gamma_id = gamma_response.json()["id"]
    client.delete(f"/api/v1/customers/{gamma_id}")

    # Search by company name
    response = client.get("/api/v1/customers/?search=Alpha")
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["company_name"] == "Alpha Services"

    # Search by contact person
    response = client.get("/api/v1/customers/?search=Betty")
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["contact_person"] == "Betty Beta"

    # Filter by status
    response = client.get("/api/v1/customers/?status=archived")
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["company_name"] == "Gamma Solutions"

    response = client.get("/api/v1/customers/?status=active")
    assert response.status_code == 200
    assert response.json()["total"] == 2
