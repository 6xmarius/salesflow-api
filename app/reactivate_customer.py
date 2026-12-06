from app.database.session import SessionLocal
from app.models.customer import Customer

def reactivate_customer(customer_id: int):
    db = SessionLocal()

    try:
        customer = db.get(Customer, customer_id)

        if customer is None:
            print("Customer not found!")
            return

        if customer.is_archived is False:
            print("Customer is active!")
            return

        customer.is_archived = False

        db.commit()
        db.refresh(customer)

        print("Customer activated successfully")
        print(f"ID: {customer.id}")
        print(f"Company: {customer.company_name}")
        print(f"New Phone: {customer.phone}")

    except:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    reactivate_customer(1)