import unittest
import train as t
import numpy as np
import pandas as pd

s = pd.read_csv("scores.csv", index_col=0)
with t.sqlite3.connect(":memory:") as db:
    t.load(db)
    t.awards(db)
    t.genres(db)
    t.people(db)
    x = t.metrics(t.panel(db))


class Checks(unittest.TestCase):
    def test_scores(self):
        self.assertFalse(s.isna().any().any())

    def test_catalog_size(self):
        self.assertTrue(len(x)==28)

    def test_film_uniqueness(self):
        self.assertTrue(x.film.is_unique)

    def test_missing_budget_count(self):
        self.assertTrue(x.multiple.isna().sum()==1)

    def test_positive_gross(self):
        self.assertTrue(x.gross.gt(0).all())

    def test_cohort_totals(self):
        self.assertTrue(t.cohort(x).films.sum()==28)

    def test_self_correlation(self):
        self.assertTrue(np.allclose(s.loc["gross"],1))

    def test_correlation_range(self):
        self.assertTrue((s.abs()<=1).all().all())
