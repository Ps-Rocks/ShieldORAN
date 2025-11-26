"""
Traffic generator for O-RAN-like network traffic.
Generates synthetic records with labeled normal vs attack (DDoS) traffic.
Writes a CSV file with features useful for detection.
"""

import argparse
import csv
import math
import random
import time
from datetime import datetime

import numpy as np
import pandas as pd


def generate_normal_record(ts, src_ip_prefix=100):
    # Simulate features: packet rate, bytes/sec, protocol, packet size mean, cell_id, ue_id
    packet_rate = max(1, int(np.random.poisson(20)))
    bytes_per_sec = int(packet_rate * np.random.normal(500, 50))
    mean_pkt_size = int(np.random.normal(500, 50))
    protocol = random.choice([6, 17])  # TCP(6), UDP(17)
    cell_id = random.randint(1, 500)
    ue_id = random.randint(1000, 20000)
    num_connections = max(1, int(np.random.poisson(3)))
    return {
        'timestamp': ts,
        'src_ip': f'192.168.{src_ip_prefix}.{random.randint(1,254)}',
        'packet_rate': packet_rate,
        'bytes_sec': bytes_per_sec,
        'mean_pkt_size': mean_pkt_size,
        'protocol': protocol,
        'cell_id': cell_id,
        'ue_id': ue_id,
        'num_connections': num_connections,
        'is_attack': 0,
    }


def generate_ddos_record(ts, spoof=False):
    packet_rate = max(50, int(np.random.poisson(200)))
    bytes_per_sec = int(packet_rate * np.random.normal(700, 100))
    mean_pkt_size = int(np.random.normal(600, 80))
    protocol = random.choice([6, 17])
    cell_id = random.randint(1, 20)  # attacks target specific cells
    ue_id = random.randint(1, 100) if not spoof else random.randint(30000, 40000)
    num_connections = max(10, int(np.random.poisson(25)))
    src_ip = f'10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}' if spoof else f'198.51.{random.randint(0,255)}.{random.randint(1,254)}'
    return {
        'timestamp': ts,
        'src_ip': src_ip,
        'packet_rate': packet_rate,
        'bytes_sec': bytes_per_sec,
        'mean_pkt_size': mean_pkt_size,
        'protocol': protocol,
        'cell_id': cell_id,
        'ue_id': ue_id,
        'num_connections': num_connections,
        'is_attack': 1,
    }


def generate_syn_flood(ts, spoof=False):
    # SYN flood: many small packets, many connections, many syn flags (simulate with packet rate and small mean size)
    packet_rate = max(200, int(np.random.poisson(400)))
    mean_pkt_size = int(np.random.normal(100, 30))
    bytes_per_sec = int(packet_rate * mean_pkt_size)
    protocol = 6  # TCP
    cell_id = random.randint(1, 20)
    ue_id = random.randint(1, 100)
    num_connections = max(50, int(np.random.poisson(200)))
    src_ip = f'203.0.{random.randint(0,255)}.{random.randint(1,254)}' if spoof else f'198.18.{random.randint(0,255)}.{random.randint(1,254)}'
    return {
        'timestamp': ts,
        'src_ip': src_ip,
        'packet_rate': packet_rate,
        'bytes_sec': bytes_per_sec,
        'mean_pkt_size': mean_pkt_size,
        'protocol': protocol,
        'cell_id': cell_id,
        'ue_id': ue_id,
        'num_connections': num_connections,
        'is_attack': 1,
        'attack_type': 'syn_flood'
    }


def generate_udp_flood(ts, spoof=False):
    # UDP flood: lots of medium sized UDP packets typical of volumetric attack
    packet_rate = max(300, int(np.random.poisson(800)))
    mean_pkt_size = int(np.random.normal(600, 150))
    bytes_per_sec = int(packet_rate * mean_pkt_size)
    protocol = 17  # UDP
    cell_id = random.randint(1, 20)
    ue_id = random.randint(1, 100)
    num_connections = max(40, int(np.random.poisson(120)))
    src_ip = f'203.0.{random.randint(0,255)}.{random.randint(1,254)}' if spoof else f'198.51.{random.randint(0,255)}.{random.randint(1,254)}'
    return {
        'timestamp': ts,
        'src_ip': src_ip,
        'packet_rate': packet_rate,
        'bytes_sec': bytes_per_sec,
        'mean_pkt_size': mean_pkt_size,
        'protocol': protocol,
        'cell_id': cell_id,
        'ue_id': ue_id,
        'num_connections': num_connections,
        'is_attack': 1,
        'attack_type': 'udp_flood'
    }


def generate_dataset(n_samples=10000, attack_ratio=0.1, output_path='data/traffic.csv'):
    rows = []
    ts = int(time.time())
    for i in range(n_samples):
        # choose normal or attack
        if random.random() < attack_ratio:
            # randomly choose attack patterns among new types
            r = random.random()
            if r < 0.4:
                row = generate_ddos_record(ts)
                row['attack_type'] = 'volumetric'
            elif r < 0.7:
                row = generate_syn_flood(ts, spoof=False)
            else:
                row = generate_udp_flood(ts, spoof=True)
        else:
            row = generate_normal_record(ts)
        # Ensure attack_type is set for normal records
        if 'attack_type' not in row:
            row['attack_type'] = 'normal'
        rows.append(row)
        ts += 1
    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    print(f"Wrote {len(df)} rows to {output_path}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Synthetic O-RAN traffic generator')
    parser.add_argument('--output', type=str, default='data/traffic.csv')
    parser.add_argument('--n_samples', type=int, default=20000)
    parser.add_argument('--attack_ratio', type=float, default=0.1)
    args = parser.parse_args()
    
    import os
    os.makedirs('data', exist_ok=True)
    generate_dataset(n_samples=args.n_samples, attack_ratio=args.attack_ratio, output_path=args.output)
