import numpy as np
import pandas as pd
from pathlib import Path

import sqlite3

DATA = Path("data")
SEED = 42




def read(name):
    return pd.read_csv(DATA / f"{name}.csv")


def unique(ids):
    if ids.empty or ids.isna().any() or not ids.is_unique:
        raise ValueError("Expected unique nonempty keys")


def finite(values):
    if not np.isfinite(values).all():
        raise ValueError("Nonfinite result")


TABLES = ["pixar_films", "box_office", "public_response", "academy", "genres", "pixar_people"]
