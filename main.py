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

from ingestion.load_parcels import *
from ingestion.load_zoning import *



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

parcels_url = (
    "https://maps.cityofmadison.com/arcgis/rest/"
    "services/Public/OPEN_DATA2/MapServer/0/query"
)

zoning_url = ("https://maps.cityofmadison.com/arcgis/rest/services/Public/OPEN_DATA/MapServer/9/query")

#madison_parcels = show_parcels(parcels_url)

madison_zoning = zoning_layer(zoning_url)

# if __name__ == "__main__":
    
#     print(f"Retrieved {len(madison_parcels)} parcels")

#     insert_parcels(madison_parcels)

# create_map(madison_parcels, madison_zoning)

if __name__ == "__main__":

    madison_zoning = zoning_layer(zoning_url)

    print(f"Retrieved {len(madison_zoning)} zoning polygons")

    insert_zoning(madison_zoning)
