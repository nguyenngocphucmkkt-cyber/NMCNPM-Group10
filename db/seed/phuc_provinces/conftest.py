def pytest_configure(config):
    config.addinivalue_line("markers", "integration: cần PostgreSQL/PostGIS thật (WORKER_TEST_DATABASE_URL)")
