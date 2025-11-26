"""
Evaluate trained models on a test set and produce evaluation plots.
"""
import argparse
import joblib
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc, precision_recall_curve
from utils import preprocess, split_data


def evaluate(input_csv, rf_path=None, iso_path=None, best_path=None):
    df = pd.read_csv(input_csv)
    X, y = preprocess(df)
    X_train, X_test, y_train, y_test = split_data(X, y, test_size=0.2)
    plt.figure(figsize=(8,6))
    if rf_path:
        rf = joblib.load(rf_path)
        y_score = rf.predict_proba(X_test)[:,1]
        fpr, tpr, _ = roc_curve(y_test, y_score)
        roc_auc = auc(fpr,tpr)
        plt.plot(fpr, tpr, label=f'RF (AUC={roc_auc:.3f})')
    if iso_path:
        iso = joblib.load(iso_path)
        pred = iso.predict(X_test)
        y_score = (-pred + 1) / 2  # map -1 -> 1, 1 -> 0 scale so anomalies high -> 1
        fpr, tpr, _ = roc_curve(y_test, y_score)
        roc_auc = auc(fpr,tpr)
        plt.plot(fpr, tpr, label=f'ISO (AUC={roc_auc:.3f})')
    if best_path:
        best = joblib.load(best_path)
        if hasattr(best, 'predict_proba'):
            y_score = best.predict_proba(X_test)[:,1]
            fpr, tpr, _ = roc_curve(y_test, y_score)
            roc_auc = auc(fpr,tpr)
            plt.plot(fpr, tpr, label=f'Best (AUC={roc_auc:.3f})')

    plt.plot([0,1],[0,1],'--', color='gray')
    plt.xlabel('FPR')
    plt.ylabel('TPR')
    plt.title('ROC Curves')
    plt.legend(loc='lower right')
    plt.savefig('models/roc.png')
    print('Saved models/roc.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=str, default='data/traffic.csv')
    parser.add_argument('--rf', type=str, default='models/rf_model.joblib')
    parser.add_argument('--iso', type=str, default='models/iso_model.joblib')
    parser.add_argument('--best', type=str, default='models/best_model.joblib')
    args = parser.parse_args()
    evaluate(args.input, args.rf, args.iso, args.best)
