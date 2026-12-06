from app.database.session import SessionLocal
from app.models.customer import Customer


def update_customer(customer_id: int):
    db = SessionLocal()

    try:
        customer = db.get(Customer, customer_id)

        if customer is None:
            print("Customer is not found!")
            return

        customer.phone = "0733000000"
        customer.is_archived = False

        db.commit()
        db.refresh(customer)

        print("Customer updated successfully")
        print(f"ID: {customer.id}")
        print(f"Company: {customer.company_name}")
        print(f"New Phone: {customer.phone}")

    except:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    update_customer(1)