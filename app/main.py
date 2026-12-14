import sqlite3

from fastapi import FastAPI, Depends, status, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database.session import get_db
from app.models.customer import Customer, normalise_company_name
from app.schemas.customer import CustomerCreate, CustomerResponse, CustomerUpdate

app = FastAPI(
    title = "SalesFlow API",
    description = "A simple customer and sales API",
    version = "1.0.0"
)

def ensure_company_name_available(
        db: Session,
        company_name: str,
        exclude_customer_id: int | None = None
):
    statement = select(Customer).where(
        Customer.company_name_normalised == normalise_company_name(company_name)
    )

    if exclude_customer_id is not None:
        statement = statement.where(
            Customer.id != exclude_customer_id
        )

    existing_customer = db.scalars(statement).first()

    if existing_customer is not None:
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail = "Company name already exists"
        )


def commit_customer_changes(db: Session) -> None:
    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if (
            getattr(exc.orig, "sqlite_errorcode", None)
            == sqlite3.SQLITE_CONSTRAINT_UNIQUE
            and
            "UNIQUE constraint failed: customers.company_name_normalised"
            in str(exc.orig)
        ):
            raise HTTPException(
                status_code = status.HTTP_409_CONFLICT,
                detail="Company name already exists"
            ) from exc

        raise

@app.get("/")
def root():
    return{"message": "Welcome to SalesFlow API"}


#Create a customer
@app.post(
    "/api/v1/customers",
    response_model = CustomerResponse,
    status_code = status.HTTP_201_CREATED
)

def create_customer(
        customer_data: CustomerCreate,
        db: Session = Depends(get_db)
):
    ensure_company_name_available(
        db,
        customer_data.company_name
    )
    customer = Customer(
        company_name = customer_data.company_name,
        contact_person = customer_data.contact_person,
        email = str(customer_data.email),
        phone = customer_data.phone
    )

    db.add(customer)

    commit_customer_changes(db)
    db.refresh(customer)

    return customer


#Get customers if they are not archived
@app.get(
    "/api/v1/customers",
    response_model = list[CustomerResponse]
)
def get_customers(
        include_archived: bool = False,
        db: Session = Depends(get_db)
):
    statement = select(Customer)

    if not include_archived:
        statement = statement.where(
            Customer.is_archived == False
        )

    customers = db.scalars(statement).all()

    return customers

#Get customer by ID
@app.get(
    "/api/v1/customers/{customer_id}",
    response_model = CustomerResponse
)

def get_customer(
        customer_id: int,
        db: Session = Depends(get_db)
):
    customer = db.get(Customer, customer_id)

    if customer is None or customer.is_archived:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Customer not found"
        )

    return customer

#Update the customer
@app.put(
  "/api/v1/customers/{customer_id}",
    response_model = CustomerResponse
)

def update_customer(
        customer_id: int,
        customer_data: CustomerCreate,
        db: Session = Depends(get_db)
):
    customer = db.get(Customer, customer_id)

    if customer is None or customer.is_archived:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Customer not found!"
        )

    ensure_company_name_available(
        db,
        customer_data.company_name,
        exclude_customer_id = customer_id
    )

    customer.company_name = customer_data.company_name
    customer.contact_person = customer_data.contact_person
    customer.email = str(customer_data.email)
    customer.phone = customer_data.phone

    commit_customer_changes(db)
    db.refresh(customer)

    return customer


#Partially update the customer
@app.patch(
    "/api/v1/customers/{customer_id}",
    response_model = CustomerResponse
)

def partially_update_customer(
        customer_id: int,
        customer_data: CustomerUpdate,
        db: Session = Depends(get_db)
):
    customer = db.get(Customer, customer_id)

    if customer is None or customer.is_archived:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Customer not found!"
        )

    update_data = customer_data.model_dump(
        exclude_unset = True
    )

    if "company_name" in update_data:
        ensure_company_name_available(
            db,
            update_data["company_name"],
            exclude_customer_id = customer_id
        )

    for field, value in update_data.items():
        setattr(customer, field, value)

    commit_customer_changes(db)
    db.refresh(customer)

    return customer


@app.patch(
    "/api/v1/customers/{customer_id)/archive",
    response_model = CustomerResponse
)

def archive_customer(
        customer_id: int,
        db: Session = Depends(get_db)
):
    customer = db.get(Customer, customer_id)

    if customer is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Customer not found!"
        )

    customer.is_archived = True

    db.commit()
    db.refresh(customer)

    return customer

@app.patch(
    "/api/v1/customers/{customer_id}/reactivate",
    response_model = CustomerResponse
)

def reactivate_customer(
        customer_id: int,
        db: Session = Depends(get_db)
):
    customer = db.get(Customer, customer_id)

    if customer is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Customer not found!"
        )

    customer.is_archived = False

    db.commit()
    db.refresh(customer)

    return customer