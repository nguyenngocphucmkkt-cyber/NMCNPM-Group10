from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from api.core.config import Settings


def make_pool(settings: Settings) -> ConnectionPool:
    return ConnectionPool(
        kwargs={**settings.connection_kwargs(), "autocommit": True, "row_factory": dict_row},
        min_size=0,
        max_size=10,
        timeout=5,
        open=False,
        check=ConnectionPool.check_connection,
    )
