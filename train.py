import numpy as np
import pandas as pd
from pathlib import Path

import sqlite3

DATA = Path("data")
SEED = 42




def read(name):
    return pd.read_csv(DATA / f"{name}.csv")
