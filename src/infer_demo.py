"""
Simple CLI to run a detection pass over a CSV file and log detections with latency and metrics.
"""
import argparse
import time
import pandas as pd
from pathlib import Path
from detector import StreamingDetector
from utils import preprocess


def run_infer(csv, rf='models/rf_model.joblib', iso='models/iso_model.joblib', best='models/best_model.joblib'):
    df = pd.read_csv(csv)
    det = StreamingDetector(rf_model_path=rf if Path(rf).exists() else None,
                             iso_model_path=iso if Path(iso).exists() else None,
                             best_model_path=best if Path(best).exists() else None)
    latencies = []
    detections = 0
    for _, row in df.iterrows():
        rec = row.to_dict()
        res = det.predict_single(rec)
        latencies.append(res.get('latency', 0))
        if res['is_attack']:
            detections += 1
    print(f'Processed {len(df)} records, detections: {detections}, avg latency: {sum(latencies)/len(latencies)*1000:.2f}ms')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', type=str, default='data/traffic.csv')
    parser.add_argument('--rf', type=str, default='models/rf_model.joblib')
    parser.add_argument('--iso', type=str, default='models/iso_model.joblib')
    args = parser.parse_args()
    run_infer(args.csv, args.rf, args.iso)
