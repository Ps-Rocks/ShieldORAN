"""
Utility functions used across project: preprocessing, feature extraction, evaluation
"""

from typing import Tuple
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split


def preprocess(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
    # Turn categorical features into numeric and drop raw IPs
    df = df.copy()
    # Extract src_ip octets as numeric features for potential patterns
    def ip_to_octets(ip):
        try:
            parts = ip.split('.')
            return [int(p) for p in parts[-2:]]
        except Exception:
            return [0, 0]

    df[['src_octet_1', 'src_octet_2']] = df['src_ip'].apply(lambda x: pd.Series(ip_to_octets(x)))
    # For UE and cell, keep numeric
    # Derived features useful for detecting DDoS patterns
    df['bytes_per_packet'] = df['bytes_sec'] / df['packet_rate'].replace(0, 1)
    df['large_pkts_pct'] = (df['mean_pkt_size'] > 600).astype(int)
    df['is_tcp'] = (df['protocol'] == 6).astype(int)
    features = [
        'packet_rate', 'bytes_sec', 'mean_pkt_size', 'bytes_per_packet', 'is_tcp', 'cell_id', 'ue_id', 'num_connections', 'src_octet_1', 'src_octet_2', 'large_pkts_pct'
    ]
    X = df[features].fillna(0)
    y = df['is_attack']
    return X, y


def split_data(X, y, test_size=0.2, random_state=42):
    return train_test_split(X, y, test_size=test_size, random_state=random_state, stratify=y)
