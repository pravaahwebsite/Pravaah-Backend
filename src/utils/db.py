from sqlalchemy import create_engine, event, Column, String, ForeignKey, DateTime, func
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from uuid import uuid4
from .settings import URL

engine = create_engine(
    URL,
    pool_pre_ping=True,
    **(
        {"connect_args": {"prepare_threshold": None}}
        if URL.startswith("postgresql")
        else {}
    ),
)
if URL.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def foreign_keys(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")


Session = sessionmaker(engine, expire_on_commit=False)


def database():
    with Session() as db:
        yield db


class Base(DeclarativeBase):
    pass


def key():
    return Column(String, primary_key=True, default=lambda: str(uuid4()))


def ref(table, **kwargs):
    return Column(
        String,
        ForeignKey(table + ".id"),
        nullable=kwargs.pop("nullable", False),
        **kwargs,
    )


def timestamp():
    return Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
