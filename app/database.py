import os

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    database_url = os.environ["DATABASE_URL"]

    return psycopg.connect(
        database_url,
        row_factory=dict_row,
        connect_timeout=5
    )