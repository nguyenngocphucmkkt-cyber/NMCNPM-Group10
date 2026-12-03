from contextlib import contextmanager


class PostgresUnitOfWork:
    def __init__(self, pool):
        self.pool = pool

    @contextmanager
    def transaction(self, *, read_only=False):
        with self.pool.connection() as conn:
            if conn.info.transaction_status.name != "IDLE":
                raise RuntimeError("UnitOfWork cần connection chưa có giao dịch ngoài.")
            with conn.transaction():
                if read_only:
                    conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                else:
                    conn.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
                yield conn

    @contextmanager
    def savepoint(self, transaction):
        with transaction.transaction():
            yield
