from sqlalchemy import Column, LargeBinary, String

from src.utils.db import Base, key


class Sponsor(Base):
    __tablename__ = "sponsors"
    id = key()
    company = Column(String, nullable=False)
    contact = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    link = Column(String)
    status = Column(String, default="pending")
    reply_text = Column(String)
    message = Column(String)
    attachment = Column(LargeBinary)
