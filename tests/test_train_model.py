import sys
sys.path.append('src')
from traffic_generator import generate_dataset
from train_model import main
import os
import pandas as pd

def test_train_model(tmp_path, monkeypatch):
    out_dir = tmp_path / 'models'
    data_path = tmp_path / 'data.csv'
    generate_dataset(n_samples=200, attack_ratio=0.15, output_path=str(data_path))
    # Run trainer main with args
    class Args:
        input = str(data_path)
        output = str(out_dir)
        test_size = 0.2
    os.makedirs(str(out_dir), exist_ok=True)
    main(Args)
    # Check models exist
    assert os.path.exists(os.path.join(str(out_dir), 'rf_model.joblib')) or os.path.exists(os.path.join(str(out_dir), 'iso_model.joblib'))
