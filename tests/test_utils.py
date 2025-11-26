import pandas as pd
import sys
sys.path.append('src')
from utils import preprocess


def test_preprocess_basic():
    df = pd.DataFrame([
        {'timestamp': 1, 'src_ip':'192.168.1.2','packet_rate':10,'bytes_sec':1000,'mean_pkt_size':500,'protocol':6,'cell_id':1,'ue_id':1000,'num_connections':1,'is_attack':0}
    ])
    X, y = preprocess(df)
    assert 'packet_rate' in X.columns
    assert len(y) == 1
