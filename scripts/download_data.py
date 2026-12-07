# Download all raw data for the project into data/raw/.
# Files are saved exactly as the servers send them (no cleaning here).
# Run from the project folder:  .venv/bin/python scripts/download_data.py

import xml.etree.ElementTree as ET
from pathlib import Path

import requests

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

# ---------------------------------------------------------------
# Source 1: OpenAQ public archive on AWS S3 (no key needed).
# Location 8876 = "Almaty", PM2.5 monitor, provider AirNow
# (the U.S. State Department monitor feed). One gzipped CSV per day.
# ---------------------------------------------------------------
BUCKET = "https://openaq-data-archive.s3.amazonaws.com"
LOCATION_ID = 8876
PREFIX = f"records/csv.gz/locationid={LOCATION_ID}/"


def list_openaq_files():
    """Ask S3 for the list of all daily files of this location."""
    keys = []
    token = None
    ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
    while True:
        params = {"list-type": "2", "prefix": PREFIX}
        if token:
            params["continuation-token"] = token
        r = requests.get(BUCKET + "/", params=params, timeout=60)
        r.raise_for_status()
        root = ET.fromstring(r.content)
        keys += [k.text for k in root.findall("s3:Contents/s3:Key", ns)]
        # S3 returns max 1000 keys per page; follow the token for the next page
        token_el = root.find("s3:NextContinuationToken", ns)
        if token_el is None:
            return keys
        token = token_el.text


def download_openaq():
    out_dir = RAW / f"openaq_location_{LOCATION_ID}"
    out_dir.mkdir(parents=True, exist_ok=True)
    keys = list_openaq_files()
    print(f"OpenAQ: {len(keys)} daily files found")
    session = requests.Session()
    for key in keys:
        target = out_dir / key.split("/")[-1]
        if target.exists():  # skip files we already have
            continue
        r = session.get(f"{BUCKET}/{key}", timeout=60)
        r.raise_for_status()
        target.write_bytes(r.content)  # keep the .csv.gz untouched
    print(f"OpenAQ: saved to {out_dir}")


# ---------------------------------------------------------------
# Source 2: Open-Meteo Historical Weather API (no key, CC BY 4.0).
# Hourly weather at the monitor's coordinates, same period as PM2.5.
# ---------------------------------------------------------------
WEATHER_URL = "https://archive-api.open-meteo.com/v1/archive"
WEATHER_PARAMS = {
    "latitude": 43.252855,
    "longitude": 76.93118,
    "start_date": "2020-04-01",
    "end_date": "2025-11-30",
    "hourly": ",".join([
        "temperature_2m",
        "relative_humidity_2m",
        "wind_speed_10m",
        "wind_direction_10m",
        "precipitation",
        "surface_pressure",
        "boundary_layer_height",
    ]),
    "timezone": "GMT",  # Open-Meteo times are UTC
}


def download_weather():
    RAW.mkdir(parents=True, exist_ok=True)
    r = requests.get(WEATHER_URL, params=WEATHER_PARAMS, timeout=300)
    r.raise_for_status()
    target = RAW / "open_meteo_almaty_hourly.json"
    target.write_bytes(r.content)  # raw JSON exactly as received
    print(f"Open-Meteo: saved {target} ({len(r.content)} bytes)")


if __name__ == "__main__":
    download_openaq()
    download_weather()
