from alembic import context
from sqlalchemy import create_engine

from app import models  # noqa: F401  (enregistre les tables)
from app.core.config import get_settings
from app.core.database import Base

engine = create_engine(get_settings().database_url)
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
