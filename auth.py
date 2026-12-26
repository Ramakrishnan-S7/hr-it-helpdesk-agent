import os

import psycopg


def check_login(employee_id, password):
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        return conn.execute("SELECT check_login(%s, %s)", (employee_id, password)).fetchone()[0]