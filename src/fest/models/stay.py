from sqlalchemy import JSON, Boolean, Column, Integer, String, false

from src.utils.db import Base, key, ref


class Stay(Base):
    __tablename__ = "accommodations"
    id = key()
    user_id = ref("users", unique=True)
    day0 = Column(Boolean, nullable=False, server_default=false())
    day1 = Column(Boolean, nullable=False)
    day2 = Column(Boolean, nullable=False)
    day3 = Column(Boolean, nullable=False)
    room = Column(String)
    category = Column(String)
    room_type = Column(String)
    student_details = Column(JSON)
    quoted_amount = Column(Integer)
    payment_id = ref("payments", nullable=True)
