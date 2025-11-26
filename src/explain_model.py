"""
Produce a SHAP summary and feature importances for the RandomForest model.
"""
import argparse
import joblib
import pandas as pd
import shap
import matplotlib.pyplot as plt

from utils import preprocess


def explain(rf_model_path, data_path):
    rf = joblib.load(rf_model_path)
    df = pd.read_csv(data_path)
    X, y = preprocess(df)
    # Use a small subset of samples for speed
    X_sample = X.sample(n=min(200, len(X)), random_state=42)
    explainer = shap.TreeExplainer(rf)
    shap_values = explainer.shap_values(X_sample)
    shap.summary_plot(shap_values, X_sample, show=False)
    plt.savefig('shap_summary.png')
    print('Saved shap_summary.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--rf', type=str, default='models/rf_model.joblib')
    parser.add_argument('--data', type=str, default='data/traffic.csv')
    args = parser.parse_args()
    explain(args.rf, args.data)
