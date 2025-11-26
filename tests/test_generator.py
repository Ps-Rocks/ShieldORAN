import sys
sys.path.append('src')
from traffic_generator import generate_dataset


def test_generate_dataset(tmp_path):
    out = tmp_path / 'traffic.csv'
    generate_dataset(n_samples=100, attack_ratio=0.2, output_path=str(out))
    assert out.exists()
    with open(out) as f:
        s = f.read()
    assert 'is_attack' in s
