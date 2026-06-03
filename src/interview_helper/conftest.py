import pytest
from testcontainers.postgres import PostgresContainer
from alembic.config import Config
from alembic import command
from pathlib import Path
from interview_helper.context_manager.database import PersistentDatabase


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="session")
def postgres_url():
    with PostgresContainer("postgres:16") as pg:
        yield pg.get_connection_url().replace("psycopg2", "psycopg")


@pytest.fixture
def db(postgres_url):
    alembic_dir = Path(__file__).parent.parent.parent / "alembic"
    alembic_cfg = Config()
    alembic_cfg.set_main_option("script_location", str(alembic_dir))
    alembic_cfg.set_main_option("sqlalchemy.url", postgres_url)
    command.upgrade(alembic_cfg, "head")
    instance = PersistentDatabase(url=postgres_url)
    yield instance
    command.downgrade(alembic_cfg, "base")
