from sqlalchemy import Column, Index, LargeBinary, Numeric, String

from src.utils.db import Base, key, ref, timestamp


class Payment(Base):
    __tablename__ = "payments"
    id = key()
    user_id = ref("users")
    reference = Column(String, nullable=False)
    checkout_id = Column(String, unique=True)
    gateway_order_id = Column(String, unique=True)
    gateway_payment_id = Column(String, unique=True)
    upi_utr = Column(String, unique=True, index=True)
    upi_proof = Column(LargeBinary)
    upi_drive_file_id = Column(String)
    amount = Column(Numeric(12, 2))
    status = Column(String, default="pending", nullable=False)
    reviewed_by = ref("users", nullable=True)
    timestamp = timestamp()


approved = Payment.status == "approved"
Index(
    "unique_approved_reference",
    Payment.reference,
    unique=True,
    postgresql_where=approved,
    sqlite_where=approved,
)
