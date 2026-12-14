from datetime import datetime

from sqlalchemy import DateTime, Boolean, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.database.base import Base

def normalise_company_name(company_name: str) -> str:
    return company_name.strip().casefold()

class Customer(Base):
    __tablename__ = "customers"

    __table_args__ = (
        UniqueConstraint(
            "company_name_normalised",
            name="uq_customers_company_name_normalised"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key = True, index = True)

    company_name: Mapped[str] = mapped_column(
        String(150),
        nullable = False
    )

    company_name_normalised: Mapped[str] = mapped_column(
        Text,
        nullable = False,
    )

    contact_person: Mapped[str] = mapped_column(
        String(100),
        nullable = False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable = False
    )

    phone: Mapped[str| None] = mapped_column(
        String(20),
        nullable = True
    )

    is_archived: Mapped[bool] = mapped_column(
        Boolean,
        default = False,
        nullable = False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default = datetime.utcnow,
        nullable = False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default = datetime.utcnow,
        onupdate = datetime.utcnow,
        nullable = False
    )

    @validates("company_name")
    def validate_company_name(self, key: str, value: str) -> str:
        cleaned_name = value.strip()
        self.company_name_normalised = normalise_company_name(cleaned_name)
        return cleaned_name
