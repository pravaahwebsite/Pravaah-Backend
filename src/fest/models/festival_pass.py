from sqlalchemy import JSON, Boolean, Column, String

from src.utils.db import Base, key, ref


class Pass(Base):
    __tablename__ = "passes"
    id = key()
    user_id = ref("users")
    payment_id = ref("payments", index=True)
    pass_type = Column(String, nullable=False)
    days = Column(JSON, nullable=False)
    events = Column(JSON, nullable=True)
    participant = Column(JSON, nullable=True)
    qr = Column(String, unique=True)
    inside = Column(Boolean, default=False, nullable=False)
