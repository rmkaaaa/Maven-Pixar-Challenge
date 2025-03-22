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


def panel(db):
    df = pd.read_sql_query("""
        SELECT f.film, f.release_date, f.run_time, b.budget, b.box_office_worldwide AS gross,
               r.rotten_tomatoes_score AS critics, r.imdb_score AS audience,
               coalesce(p.wins, 0) AS wins, g.genre_count, c.contributors
        FROM pixar_films f
        LEFT JOIN box_office b USING(film)
        LEFT JOIN public_response r USING(film)
        LEFT JOIN prizes p USING(film)
        LEFT JOIN tags g USING(film)
        LEFT JOIN credits c USING(film)
        ORDER BY f.release_date
    """, db)
    unique(df.film)
    return df


def metrics(df):
    x = df.copy()
    x["multiple"] = x.gross / x.budget.where(x.budget > 0)
    year = pd.to_datetime(x.release_date).dt.year
    x["period"] = np.select([year < 2020, year <= 2022], ["1995–2019", "2020–22"], "2023–24")
    x["millions"] = x.gross / 1e6
    return x


def cohort(df):
    return df.groupby("period").agg(films=("film", "size"), known_budgets=("multiple", "count"),
                                    gross_m=("millions", "median"), multiple=("multiple", "median"),
                                    critics=("critics", "median"), audience=("audience", "median"))


def association(df):
    return df[["gross", "multiple", "critics", "audience", "wins"]].corr(method="spearman")


def sensitivity(df):
    return pd.DataFrame({"all": association(df).gross,
                         "outside_2020_22": association(df[df.period != "2020–22"]).gross})


def audit(df):
    return pd.DataFrame({"known": df.count(), "missing": df.isna().sum()})


def plot(df):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    for (label, group), color in zip(df.groupby("period"), ["#24549a", "#cf572d", "#027765"]):
        ax.scatter(group.audience, group.millions, label=label, color=color, s=60)
    for row in df.nlargest(3, "gross").itertuples():
        ax.annotate(row.film, (row.audience, row.millions), xytext=(-6, 6),
                    ha="right", textcoords="offset points")
    ax.set(xlabel="IMDb score", ylabel="Worldwide gross (USD millions)", ylim=(-50, 1900))
    ax.set_title("Pixar releases by audience rating and worldwide gross", loc="left")
    ax.legend(frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig("releases.png", dpi=115)
    plt.close(fig)


def main():
    with sqlite3.connect(":memory:") as db:
        load(db)
        awards(db)
        genres(db)
        people(db)
        df = metrics(panel(db))
    cohort(df).to_csv("periods.csv")
    audit(df).to_csv("coverage.csv")
    sensitivity(df).to_csv("scores.csv")
    print(cohort(df), sensitivity(df), df.nlargest(3, "gross").film.tolist())
    plot(df)


if __name__ == "__main__":
    main()
