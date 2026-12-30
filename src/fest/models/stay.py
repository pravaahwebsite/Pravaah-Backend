from sqlalchemy import Boolean, Column, String

from src.utils.db import Base, key, ref


class Stay(Base):
    __tablename__ = "accommodations"
    id = key()
    user_id = ref("users", unique=True)
    day1 = Column(Boolean, nullable=False)
    day2 = Column(Boolean, nullable=False)
    day3 = Column(Boolean, nullable=False)
    room = Column(String)
    category = Column(String)
    room_type = Column(String)
    payment_id = ref("payments", nullable=True)
