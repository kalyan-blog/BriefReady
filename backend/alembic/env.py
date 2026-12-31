from alembic import context
from app.database.base import Base
from app.database.session import engine
from app.core.config import settings
from sqlalchemy import create_engine
import app.models  # noqa: F401

if context.is_offline_mode():
    context.configure(dialect_name="postgresql", target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    direct = settings().database_url_unpooled.get_secret_value()
    migration_engine = create_engine(direct, hide_parameters=True) if direct else engine
    with migration_engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
