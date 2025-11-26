"""
Detector for streaming inference and simulated mitigation.
"""

import joblib
import numpy as np
import pandas as pd
import time
from typing import List

from utils import preprocess


class StreamingDetector:
    def __init__(self, rf_model_path=None, iso_model_path=None, best_model_path=None):
        self.rf = joblib.load(rf_model_path) if rf_model_path else None
        self.iso = joblib.load(iso_model_path) if iso_model_path else None
        self.best = joblib.load(best_model_path) if best_model_path else None
        self.blocked = set()

    def predict_single(self, record: dict) -> dict:
        # record is a raw dict from generator; transform and predict
        t0 = time.time()
        df = pd.DataFrame([record])
        X, _ = preprocess(df)
        rf_pred = None
        iso_pred = None
        if self.best is not None:
            pred_best = int(self.best.predict(X)[0])
        else:
            pred_best = None
        if self.rf is not None:
            rf_pred = int(self.rf.predict(X)[0])
        if self.iso is not None:
            pred = self.iso.predict(X)
            iso_pred = 1 if pred[0] == -1 else 0
        # majority voting / logic
        is_attack = None
        if pred_best is not None:
            # if there's a single best model, defer to it
            is_attack = pred_best
        elif rf_pred is not None and iso_pred is not None:
            is_attack = 1 if (rf_pred + iso_pred) >= 1 else 0
        elif rf_pred is not None:
            is_attack = rf_pred
        elif iso_pred is not None:
            is_attack = iso_pred
        else:
            is_attack = 0
        latency = time.time() - t0
        return {'src_ip': record['src_ip'], 'is_attack': is_attack, 'rf': rf_pred, 'iso': iso_pred, 'latency': latency}

    def block_ip(self, ip: str):
        self.blocked.add(ip)

    def unblock_ip(self, ip: str):
        self.blocked.discard(ip)

    def is_blocked(self, ip: str) -> bool:
        return ip in self.blocked

    def simulate_stream(self, generator, throttle=0.01):
        # generator yields raw dicts
        for rec in generator:
            res = self.predict_single(rec)
            # apply mitigation (simple blocking)
            if res['is_attack']:
                self.block_ip(res['src_ip'])
            yield rec, res, self.is_blocked(res['src_ip'])
            time.sleep(throttle)
