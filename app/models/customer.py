from datetime import datetime

from sqlalchemy import DateTime, Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base

class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key = True, index = True)

    company_name: Mapped[str] = mapped_column(
        String(150),
        nullable = False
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
