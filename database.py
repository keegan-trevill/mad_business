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

def insert_parcels(madison_parcels):
    conn = connect_db()
    cursor = conn.cursor()

    for feature in madison_parcels:

        parcel_id = feature["properties"]["Parcel"]
        geometry = json.dumps(feature["geometry"])

        cursor.execute("""
            INSERT INTO parcels (parcel_id, geom)
            VALUES (%s, ST_Multi(ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326)))
            ON CONFLICT (parcel_id) DO NOTHING;
        """, (parcel_id, geometry))

    conn.commit()
    cursor.close()
    conn.close()

    print("Successfully inserted parcels!")

