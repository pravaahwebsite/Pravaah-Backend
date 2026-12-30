from sqlalchemy import Boolean, Column, Index, String, false

from src.utils.db import Base, key


class User(Base):
    __tablename__ = "users"
    id = key()
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    password_hash = Column(String)
    firebase_uid = Column(String, unique=True)
    role = Column(String, default="user", nullable=False)
    is_primary = Column(Boolean, default=False, server_default=false(), nullable=False)
    phone = Column(String)
    gender = Column(String)
    college = Column(String)
    photo = Column(String)


Index(
    "uq_users_single_primary",
    User.is_primary,
    unique=True,
    postgresql_where=User.is_primary.is_(True),
    sqlite_where=User.is_primary.is_(True),
)
