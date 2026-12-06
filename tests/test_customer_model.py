
from app.models.customer import Customer


def test_customer_model_creation():
    customer = Customer(
        company_name="TechSolutions SRL",
        contact_person="Andrei Popescu",
        email="andrei@techsolutions.ro",
        phone="0722000000"
    )

    assert customer.company_name == "TechSolutions SRL"
    assert customer.email == "andrei@techsolutions.ro"
    assert customer.is_archived is None
