
from fastapi import FastAPI, Depends, status, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database.session import get_db
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerResponse

app = FastAPI(
    title = "SalesFlow API",
    description = "A simple customer and sales API",
    version = "1.0.0"
)

@app.get("/")
def root():
    return{"message": "Welcome to SalesFlow API"}


@app.post(
    "/api/v1/customers",
    response_model = CustomerResponse,
    status_code = status.HTTP_201_CREATED
)

def create_customer(
        customer_data: CustomerCreate,
        db: Session = Depends(get_db)
):
    customer = Customer(
        company_name = customer_data.company_name,
        contact_person = customer_data.contact_person,
        email = str(customer_data.email),
        phone = customer_data.phone
    )

    db.add(customer)
    db.commit()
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