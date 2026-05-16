import pandas as pd
import numpy as np
from tqdm import tqdm
import os
from pathlib import Path


def _load_local_secrets():
    """Load local .env files without adding an extra dependency."""
    repo_root = Path(__file__).resolve().parents[3]
    env_files = (
        Path(".env.local"),
        Path(".env"),
        repo_root / ".env.local",
        repo_root / ".env",
    )

    for env_file in env_files:
        if not env_file.exists():
            continue

        for line in env_file.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_local_secrets()


def _get_arcgis_client():
    from arcgis.gis import GIS
    from arcgis.geocoding import geocode

    username = os.getenv("ARCGIS_USERNAME")
    password = os.getenv("ARCGIS_PASSWORD")

    if not username or not password:
        raise RuntimeError(
            "Missing ArcGIS credentials. Set ARCGIS_USERNAME and "
            "ARCGIS_PASSWORD in your environment or in a local .env.local file."
        )

    GIS(username=username, password=password)
    return geocode

def get_coordinates(address:str):
    try:
        geocode = _get_arcgis_client()
        best_result = geocode(address)
        best_result = best_result[0]
        return(pd.Series(dict(
            lat=best_result['location']['y'],
            lon=best_result['location']['x'],
            score=best_result['score']
        )))
    except IndexError as e:
        # Cuando básciamente no encontró un resultado
        return(pd.Series(dict(
            lat=np.nan,
            lon=np.nan,
            score=np.nan
        )))
    except Exception as e:
        print(e)
        return e

def get_geocode(addresses:pd.DataFrame, verbose=0, load=False):
    addresses = addresses.copy()

    tqdm.pandas()

    addresses = (
        addresses.astype(str)
        .add(', ').sum(axis=1)
        .str.rstrip(', ')
        .str.replace('nan, ', '')
        .str.replace('\?', 'ñ')
    )

    df_coords = addresses.progress_apply(get_coordinates)
    return df_coords
