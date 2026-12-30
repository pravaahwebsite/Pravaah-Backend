from alembic import context
from sqlalchemy import create_engine

import src.fest.models  # noqa: F401
import src.users.models  # noqa: F401
from src.utils.db import Base, engine

# Alembic rebuilds SQLite tables to alter unique constraints. Run that work
# on a dedicated connection, then check that every foreign key still resolves.
sqlite = engine.dialect.name == "sqlite"
migration_engine = create_engine(engine.url) if sqlite else engine
with migration_engine.begin() as connection:
    if sqlite:
        connection.exec_driver_sql("BEGIN")
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
    if sqlite and connection.exec_driver_sql("PRAGMA foreign_key_check").first():
        raise RuntimeError("The migration left an invalid SQLite foreign key.")
