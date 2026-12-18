import psycopg
from getpass import getpass
from database import connect_db 
import requests
import json

#Shows Madison tax parcels in geopandas. Hardcoded to represent the number of tax parcels as of 11/24/2026. Calls each API in chunks of 200
#as it is the max allowed under arcGIS rest API. Future use can call the returnCountOnly to replace
#hardcode. 
def show_parcels(url):

    all_parcels = []
    for offset in range(0, 82750, 2000):
        params = {
        "where": "1=1",
        "outFields": "Parcel", 
        "f": "geojson",
        "returnGeometry": "true",
        "resultRecordCount": 2000,
        "resultOffset": offset,
        "orderByFields": "OBJECTID ASC",
        "outSR": 4326
    }
        response = requests.get(url, params=params, timeout=60)
        response.raise_for_status()

        data = response.json()
        
        all_parcels.extend(data["features"])

    return all_parcels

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

