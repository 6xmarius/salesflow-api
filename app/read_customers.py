from app.database.session import SessionLocal
from app.models.customer import Customer

def read_customers():
    db = SessionLocal()

    try:
        customers = db.query(Customer).all()

        for customer in customers:
            print(
                f"ID: {customer.id} | "
                f"Company: {customer.company_name} | "
                f"Email: {customer.email} | "
                f"Phone: {customer.phone}"
            )

    finally:
        db.close()

if __name__ == "__main__":
    read_customers()