"""
Run a complete demo: generate dataset, train models, and run a quick streaming simulation (non-streamlit)
"""
import os
from traffic_generator import generate_dataset
from train_model import train_random_forest, train_isolation_forest, print_metrics
from utils import preprocess, split_data
import pandas as pd
from pathlib import Path
import joblib


def run_demo():
    os.makedirs('data', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    generate_dataset(n_samples=2000, attack_ratio=0.15, output_path='data/traffic.csv')
    df = pd.read_csv('data/traffic.csv')
    X, y = preprocess(df)
    X_train, X_test, y_train, y_test = split_data(X, y, test_size=0.2)
    # train and save
    rf = train_random_forest(X_train, y_train, X_test, y_test, Path('models'))
    iso = train_isolation_forest(X_train, y_train, X_test, y_test, Path('models'))
    print('Demo complete.')

if __name__ == '__main__':
    run_demo()
