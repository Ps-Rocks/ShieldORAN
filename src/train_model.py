"""
Train detection models (RandomForest and IsolationForest) and save model artifacts.
"""

import argparse
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

from utils import preprocess, split_data


def train_random_forest(X_train, y_train, X_test, y_test, out_dir: Path):
    rf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    y_pred = rf.predict(X_test)
    rf_metrics = print_metrics(y_test, y_pred, 'RandomForest')
    # Save model
    joblib.dump(rf, out_dir / 'rf_model.joblib')
    print('Saved RandomForest model to', out_dir / 'rf_model.joblib')
    return rf, rf_metrics


def train_isolation_forest(X_train, y_train, X_test, y_test, out_dir: Path):
    # behaviour parameter removed in modern sklearn; fit on normal samples only
    iso = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
    # IsolationForest expects 1/-1 where -1 is anomaly; we fit only on normal samples for unsupervised use
    normal_samples = X_train[y_train == 0]
    iso.fit(normal_samples)
    # Predict: -1 anomaly, 1 normal
    pred = iso.predict(X_test)
    y_pred = np.where(pred == -1, 1, 0)
    iso_metrics = print_metrics(y_test, y_pred, 'IsolationForest')
    joblib.dump(iso, out_dir / 'iso_model.joblib')
    print('Saved IsolationForest model to', out_dir / 'iso_model.joblib')
    return iso, iso_metrics


def print_metrics(y_true, y_pred, label='Model'):
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    print(f"{label} -- acc: {acc:.4f}, prec: {prec:.4f}, rec: {rec:.4f}, f1: {f1:.4f}, fpr: {fpr:.4f}")
    return {'label': label, 'accuracy': acc, 'precision': prec, 'recall': rec, 'f1': f1, 'fpr': fpr}


def main(args):
    data = pd.read_csv(args.input)
    X, y = preprocess(data)
    X_train, X_test, y_train, y_test = split_data(X, y, test_size=args.test_size)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    results = []
    # Random Forest
    rf, rf_metrics = train_random_forest(X_train, y_train, X_test, y_test, out_dir)
    # Isolation Forest
    iso, iso_metrics = train_isolation_forest(X_train, y_train, X_test, y_test, out_dir)
    # Evaluate models and save selected metrics
    results.append({'model': 'RandomForest', **rf_metrics})
    results.append({'model': 'IsolationForest', **iso_metrics})
    metrics_df = pd.DataFrame(results)
    metrics_df.to_csv(out_dir / 'metrics.csv', index=False)
    print('Saved metrics to', out_dir / 'metrics.csv')
    # Heuristic: pick highest F1 model
    best = metrics_df.sort_values('f1', ascending=False).iloc[0]
    if best['model'] == 'RandomForest':
        joblib.dump(rf, out_dir / 'best_model.joblib')
        print('Saved best_model.joblib -> RandomForest')
    else:
        joblib.dump(iso, out_dir / 'best_model.joblib')
        print('Saved best_model.joblib -> IsolationForest')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=str, default='data/traffic.csv')
    parser.add_argument('--output', type=str, default='models/')
    parser.add_argument('--test_size', type=float, default=0.2)
    args = parser.parse_args()

    os.makedirs('models', exist_ok=True)
    main(args)
