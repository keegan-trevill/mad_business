from urllib import response
from xml.sax.handler import all_features

import requests
import json
from pprint import pprint
import matplotlib.pyplot as plt
import geopandas as gpd
from shapely.geometry import Polygon
import psycopg
from getpass import getpass

from database import *




parcels_url = (
    "https://maps.cityofmadison.com/arcgis/rest/"
    "services/Public/OPEN_DATA2/MapServer/0/query"
)
zoning_url = ("https://maps.cityofmadison.com/arcgis/rest/services/Public/OPEN_DATA/MapServer/9/query")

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
#Calls the Madison arcGIS rest API that contains the zoning data. 
def zoning_layer(url):
    all_parcels = []
    for offset in range(0, 10, 10):
        params = {
            "where": "1=1",
            "f": "geojson",
            "outfields": "ZONING_CODE",
            "returnGeometry": "true",
            "resultOffset": offset,
            "orderByFields": "OBJECTID ASC",
            "outSR": 4326
        }
        response = requests.get(url, params=params, timeout=60)
        response.raise_for_status()
        data = response.json()
        all_parcels.extend(data["features"])

    return all_parcels

#Creates two different geodataframes and plots them with mat plot lib. 
def create_map(madison_parcels, madison_zoning):
    parcels_gdf = gpd.GeoDataFrame.from_features(
        madison_parcels,
        crs="EPSG:4326"
        )
    zoning_gdf = gpd.GeoDataFrame.from_features(
            madison_zoning,
            crs="EPSG:4326"
            )

    fig, ax = plt.subplots(figsize=(12, 12))

    zoning_gdf.plot(
        ax = ax,
        figsize=(12, 12),
        column = "ZONING_CODE",
        linewidth=0.1)
    parcels_gdf.plot(
            ax = ax,
            figsize=(12, 12),
            facecolor="none",
            edgecolor="black",
            linewidth=0.1)
    
    plt.title("City of Madison Zoning Parcels")
    plt.show()

def db_connect():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM parcels;")
    results = cursor.fetchall()
    print(results)
    print("Successfully connected to PostgreSQL!")
    conn.close()


if __name__ == "__main__":

    madison_parcels = show_parcels(parcels_url)

    print(f"Retrieved {len(madison_parcels)} parcels")

    insert_parcels(madison_parcels)

#madison_zoning = zoning_layer(zoning_url)

#create_map(madison_parcels, madison_zoning)
