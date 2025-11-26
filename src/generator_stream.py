"""
A small helper to produce a Python generator that yields traffic dicts from a CSV or in-memory.
"""
import pandas as pd


def generator_from_csv(csv_path):
    df = pd.read_csv(csv_path)
    for _, r in df.iterrows():
        yield r.to_dict()


def sample_generator(records):
    for r in records:
        yield r


if __name__ == '__main__':
    g = generator_from_csv('data/traffic.csv')
    for i in range(10):
        print(next(g))
