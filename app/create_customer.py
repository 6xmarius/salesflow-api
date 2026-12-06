from app.database.session import SessionLocal
from app.models.customer import Customer

def create_customer():
    db = SessionLocal()

    try:
        customer = Customer(
            company_name = "TechSolutions SRL",
            contact_person = "Andrei Popescu",
            email = "andrei@techsolutions.ro",
            phone = "0722000000"
        )

        db.add(customer)
        db.commit()
        db.refresh(customer)

        print("Customer created successfully!")
        print(f"ID: {customer.id}")
        print(f"Company: {customer.company_name}")

    except Exception:
            db.rollback()
            raise

    finally:
        db.close()


if __name__ == "__main__":
    create_customer()
