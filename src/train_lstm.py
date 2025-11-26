"""
Optional LSTM model training for sequential detection (stub).
"""
import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.optimizers import Adam
from sklearn.preprocessing import StandardScaler

from utils import preprocess


def create_seq_data(X, y, seq_len=5):
    # Create simple fixed-length sequences for LSTM
    data = X.values
    labels = y.values
    X_seq = []
    y_seq = []
    for i in range(len(data) - seq_len + 1):
        X_seq.append(data[i:i+seq_len])
        # If any label in the sequence is 1 -> label the sequence as attack
        y_seq.append(1 if labels[i:i+seq_len].sum() > 0 else 0)
    return np.array(X_seq), np.array(y_seq)


def train_lstm(data_path, output='models/lstm.h5'):
    df = pd.read_csv(data_path)
    X, y = preprocess(df)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)
    X_seq, y_seq = create_seq_data(pd.DataFrame(Xs), y, seq_len=5)

    model = Sequential([
        LSTM(32, input_shape=X_seq.shape[1:]),
        Dense(1, activation='sigmoid')
    ])
    model.compile(loss='binary_crossentropy', optimizer=Adam(1e-3), metrics=['accuracy'])
    model.fit(X_seq, y_seq, epochs=3, batch_size=64)
    model.save(output)
    print('Saved LSTM to', output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=str, default='data/traffic.csv')
    parser.add_argument('--output', type=str, default='models/lstm.h5')
    args = parser.parse_args()
    train_lstm(args.data, args.output)
