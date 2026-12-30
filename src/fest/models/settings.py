from sqlalchemy import JSON, Column, Integer

from src.utils.db import Base, key


class Settings(Base):
    __tablename__ = "settings"
    id = key()
    male_rooms = Column(Integer)
    female_rooms = Column(Integer)
    per_room = Column(Integer)
    data = Column(JSON)
