import psycopg
from getpass import getpass
from database import *
import json
import requests

def get_record_count(url):
    params = {
        "where": "1=1",
        "returnCountOnly": "true",
        "f": "json"
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()

    data = response.json()

    return data["count"]

#Calls the Madison arcGIS rest API that contains the zoning data. 
def zoning_layer(url):
    all_zoning = []
    total_records = get_record_count(url)

    print(f"Total zoning records: {total_records}")

    for offset in range(0, total_records, 2000):
        params = {
            "where": "1=1",
            "f": "geojson",
            "outFields": "OBJECTID,ZONING_CODE",
            "returnGeometry": "true",
            "resultRecordCount": 2000,
            "resultOffset": offset,
            "orderByFields": "OBJECTID ASC",
            "outSR": 4326
        }

        response = requests.get(url, params=params, timeout=60)
        response.raise_for_status()

        data = response.json()

        if "error" in data:
            raise RuntimeError(data["error"])

        all_zoning.extend(data["features"])

        print(f"Retrieved {len(all_zoning)} of {total_records}")

    if len(all_zoning) != total_records:
        raise RuntimeError("Retrieved record count does not match API count")

    return all_zoning


def insert_zoning(madison_zoning):
    conn = connect_db()
    cursor = conn.cursor()

    for feature in madison_zoning:

        zoning_id = feature["properties"]["OBJECTID"]
        zoning_code = feature["properties"]["ZONING_CODE"]
        geometry = json.dumps(feature["geometry"])

        cursor.execute("""
            INSERT INTO zoning (zoning_id, zoning_code, geom)
            VALUES (
                %s,
                %s,
                ST_Multi(
                    ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326)
                )
            )
            ON CONFLICT (zoning_id) DO UPDATE SET
                zoning_code = EXCLUDED.zoning_code,
                geom = EXCLUDED.geom;
        """, (zoning_id, zoning_code, geometry))

    conn.commit()
    cursor.close()
    conn.close()

    print("Successfully inserted zoning!")

