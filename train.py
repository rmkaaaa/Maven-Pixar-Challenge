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


def load(db):
    schema = read("pixar_data_dictionary")
    for name in TABLES:
        df = read(name)
        missing = set(schema.loc[schema.Table == name, "Field"]) - set(df)
        if missing:
            print(name, missing)
        if name in TABLES[:3]:
            unique(df.film)
        df.to_sql(name, db, index=False, if_exists="replace")


def awards(db):
    db.execute("""CREATE VIEW prizes AS
        SELECT film, sum(status LIKE 'Won%') AS wins
        FROM academy GROUP BY film""")


def genres(db):
    db.execute("""CREATE VIEW tags AS
        SELECT film, count(DISTINCT value) AS genre_count
        FROM genres WHERE category='Genre' GROUP BY film""")


def people(db):
    db.execute("""CREATE VIEW credits AS
        SELECT film, count(DISTINCT name) AS contributors
        FROM pixar_people GROUP BY film""")
