import psycopg
from getpass import getpass

import json

def connect_db():
    conn = psycopg.connect(
        dbname="mad_business",
        user="postgres",
        password=getpass("Database password: "),
        host="localhost",
        port=5432
    )

    return conn