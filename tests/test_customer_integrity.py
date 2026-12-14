import pytest

from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.base import Base
from app.models.customer import Customer
from app.main import commit_customer_changes

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(bind=engine)

    with Session(engine) as session:
        yield session

    engine.dispose()

#Valid customer Test Case
def test_commit_valid_customer(db_session):
    customer = Customer(
        company_name="Microsoft SRL",
        contact_person="John Smith",
        email="john@microsoft.com"
    )

    db_session.add(customer)

    commit_customer_changes(db_session)

    saved_customer = db_session.get(Customer, customer.id)

    assert saved_customer is not None
    assert saved_customer.company_name == "Microsoft SRL"
    assert saved_customer.company_name_normalised == "microsoft srl"
    assert saved_customer.is_archived is False


#Duplicate customer Test Case
def test_commit_duplicate_customer(db_session):
    first_customer = Customer(
        company_name="Microsoft SRL",
        contact_person="John Smith",
        email="john@microsoft.com"
    )

    db_session.add(first_customer)
    commit_customer_changes(db_session)


    duplicate_customer = Customer(
        company_name="MICROSOFT SRL",
        contact_person="John Smith",
        email="john@microsoft.com"
    )

    db_session.add(duplicate_customer)

    with pytest.raises(HTTPException) as exc_info:
        commit_customer_changes(db_session)

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Company name already exists"


#Unexpected IntegrityError Test Case
def test_commit_invalid_customer(db_session):
    customer = Customer(
        company_name="Microsoft SRL",
        contact_person=None,
        email="john@microsoft.com"
    )

    db_session.add(customer)

    with pytest.raises(IntegrityError) as exc_info:
        commit_customer_changes(db_session)

    assert (
        "NOT NULL constraint failed: customers.contact_person"
        in str(exc_info.value.orig)
    )


#Session recovery after rollback Test Case
def test_session_recovery_after_rollback(db_session):
    first_customer = Customer(
        company_name="Microsoft SRL",
        contact_person="John Smith",
        email="john@microsoft.com"
    )

    db_session.add(first_customer)
    commit_customer_changes(db_session)

    duplicate_customer = Customer(
        company_name="MICROSOFT SRL",
        contact_person="John Smith",
        email="john@microsoft.com"
    )

    db_session.add(duplicate_customer)

    with pytest.raises(HTTPException):
        commit_customer_changes(db_session)

    new_customer = Customer(
        company_name="Google SRL",
        contact_person="Alex Smith",
        email="alex@google.com"
    )

    db_session.add(new_customer)
    commit_customer_changes(db_session)

    saved_customer = db_session.get(
        Customer, new_customer.id
    )

    assert saved_customer is not None
    assert saved_customer.company_name == "Google SRL"


#Data integrity after rollback Test Case
def test_data_integrity_after_rollback(db_session):
    first_customer = Customer(
        company_name="Microsoft SRL",
        contact_person="John Smith",
        email="john@microsoft.com"
    )

    db_session.add(first_customer)
    commit_customer_changes(db_session)

    new_customer = Customer(
        company_name="Google SRL",
        contact_person="Alex Smith",
        email="alex@google.com"
    )

    duplicate_customer = Customer(
        company_name="MICROSOFT SRL",
        contact_person="Jane Smith",
        email="jane@microsoft.com"
    )

    db_session.add(new_customer)
    db_session.add(duplicate_customer)

    with pytest.raises(HTTPException):
        commit_customer_changes(db_session)

    customers = db_session.scalars(
        select(Customer)
    ).all()


    assert len(customers) == 1
    assert customers[0].company_name == "Microsoft SRL"
    assert customers[0].contact_person == "John Smith"
    assert customers[0].email == "john@microsoft.com"