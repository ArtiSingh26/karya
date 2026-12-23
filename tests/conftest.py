import pytest
from dotenv import dotenv_values
from psycopg.conninfo import conninfo_to_dict

from app.database import get_connection


@pytest.fixture
def reset_tasks(monkeypatch):
    config = dotenv_values(".env.test")
    test_database_url = config.get("TEST_DATABASE_URL")

    if not test_database_url:
        pytest.fail("TEST_DATABASE_URL is missing")

    connection_info = conninfo_to_dict(test_database_url)

    if (
        connection_info.get("dbname") != "karya_test"
        or connection_info.get("port") != "5433"
        or connection_info.get("host") != "127.0.0.1"
        or connection_info.get("user") != "karya_test"
    ):
        pytest.fail("Unsafe test database configuration")

    monkeypatch.setenv("DATABASE_URL", test_database_url)

    def clear_tasks():
        with get_connection() as conn:
            database = conn.execute(
                "SELECT current_database() AS name"
            ).fetchone()

            if database["name"] != "karya_test":
                pytest.fail("Refusing to clear non-test database")

            conn.execute(
                "TRUNCATE TABLE tasks RESTART IDENTITY"
            )

    clear_tasks()

    yield

    clear_tasks()