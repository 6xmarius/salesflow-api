"""Add normalized company name

Revision ID: 8a2ad9711c79
Revises: 07471bf15764
Create Date: 2026-12-08 02:51:06.849943

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8a2ad9711c79'
down_revision: Union[str, Sequence[str], None] = '07471bf15764'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Step 1: Add a nullable column
    op.add_column(
        'customers',
        sa.Column(
            'company_name_normalised',
            sa.Text(),
            nullable=True
        )
    )

    # Step 2: Backfill existing customer records
    connection = op.get_bind()

    customers = connection.execute(
        sa.text("SELECT id, company_name FROM customers")
    ).fetchall()

    for customer in customers:
        normalised_name = customer.company_name.strip().casefold()

        connection.execute(
            sa.text("""
                UPDATE customers
                SET company_name_normalised = :name
                WHERE id = :id
            """),
            {
                "name": normalised_name,
                "id": customer.id
            }
        )

    # Step 3: Enforce database constraints
    with op.batch_alter_table('customers') as batch_op:
        batch_op.alter_column(
            'company_name_normalised',
            existing_type=sa.Text(),
            nullable=False
        )

        batch_op.create_unique_constraint(
            'uq_customers_company_name_normalised',
            ['company_name_normalised']
        )


def downgrade() -> None:
    with op.batch_alter_table('customers') as batch_op:
        batch_op.drop_constraint(
            'uq_customers_company_name_normalised',
            type_='unique'
        )

        batch_op.drop_column(
            'company_name_normalised'
        )