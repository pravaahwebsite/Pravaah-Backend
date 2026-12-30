from sqlalchemy import CheckConstraint, Column, Numeric, String

from src.utils.db import Base, timestamp


class UpiCredit(Base):
    __tablename__ = "upi_credits"
    __table_args__ = (CheckConstraint("amount > 0", name="positive_upi_credit"),)

    utr = Column(String(12), primary_key=True)
    amount = Column(Numeric(12, 2), nullable=False)
    recorded_at = timestamp()
