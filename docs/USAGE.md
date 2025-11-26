# ShieldORAN – Project: Real-Time DDoS Detection (Tech-Layman Guide)

This document explains what this repository does and how you (a technically-minded non-specialist) can use it to experiment with real-time DDoS detection for O-RAN-style networks.

## TL;DR (Short summary) ✅
- This repo is a prototype: it simulates network traffic, learns models to spot suspicious traffic (DDoS attacks), and visualizes the results in a real-time dashboard.
- It includes three main parts:
  1. Traffic Simulator: creates realistic-looking network traffic (normal + attack scenarios).
  2. ML Detection Engine: trains models to classify traffic as normal or attack (Random Forest, Isolation Forest, LSTM stub).
  3. Dashboard: a Streamlit user interface that streams traffic, shows detections, and simulates mitigation (blocking attacker IPs).

## What exactly is this? (Explained in layman + low-level tech)
- Think of it as a small observability and decision-making lab for network security.
  - The Traffic Generator produces synthetic network connection information (packet rate, bytes/sec, protocol, number of connections, etc.).
  - The ML Detector looks at those metrics and decides whether something looks like a DDoS attack.
  - The Dashboard shows the traffic in (near) real-time and lets you visualize and simulate mitigation: blocking IPs flagged as malicious.
- Models:
  - RandomForest (it's a supervised classifier — needs labeled data to learn what an attack *looks like*).
  - IsolationForest (unsupervised anomaly detection — it learns typical "normal" behavior, and anything unusual becomes suspect).
  - LSTM (optional): a basic sequential model to catch patterns over time (good for time-series behaviour).
- Explainability: We use SHAP to show *why* the model flagged a record as suspicious.
- Outputs and metrics: we compute accuracy, precision, recall, F1-score, false-positive-rate (FPR), and detection latency (how long predictions take).

## Why this is useful
- Real networks are noisy. Interpretable prototypes help you: understand detection limits, evaluate mitigation strategies, and experiment with new attack patterns safely.
- O-RAN-like testbeds often need quick detection and automated mitigation. This demo helps prototype ideas before integrating into a real RIC or RAN management stack.

## Quick Setup (developer’s friendly) 🧭
1. Create and activate a Python virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies (basic):

```bash
pip install -r requirements.txt
```

3. Generate data, train, and run the dashboard one-shot:

```bash
bash run_demo.sh
```

This script creates a Python venv, installs requirements, creates synthetic data, trains models, generates explanations and plots, and launches the Streamlit dashboard.

If you prefer to run steps individually:

- Generate dataset:
```bash
python src/traffic_generator.py --n_samples 5000 --attack_ratio 0.12
```
- Train models:
```bash
python src/train_model.py --input data/traffic.csv --output models/
```
- Evaluate:
```bash
python src/evaluate.py --input data/traffic.csv --rf models/rf_model.joblib --iso models/iso_model.joblib --best models/best_model.joblib
```
- Run dashboard:
```bash
streamlit run src/app.py
```

## Dashboard: What to expect & how to use 🖥️
- Start the dashboard and select whether to use a generated dataset or upload your own CSV.
- The UI shows:
  - Live traffic stream and recent events (last N records).
  - A simple line chart for packet rate with attack flags (red/green).
  - Metrics: number of events, number of predicted detections, average detection latency.
  - A blocklist of IPs that the demo model simulates blocking for mitigation.
  - An optional SHAP explanation (for the RandomForest model) in the sidebar when a sample is flagged.

Global controls on the sidebar:
- Throttle (seconds per record): slow/speed up the simulated stream.
- Mitigation (checkbox): enable/disable simulated blocking behavior.
- Clear block list: remove IPs from the simulated blocklist.

## How detection logic works (brief) 🔎
- Each record from the traffic generator is transformed to a feature set (packet_rate, bytes/sec, mean packet size, protocol, derived features such as bytes_per_packet, is_tcp, etc.).
- The RandomForest makes a supervised classification: attack vs normal.
- The IsolationForest is trained on normal traffic and flags anomalies in a more generic way.
- The system decides with a simple heuristic:
  - If a single 'best' model was selected at training, use that.
  - Otherwise, a naive voting rule between the RF and ISO model can be used.
- If an IP is predicted as attack, the dashboard simulates blocking it (adds to blocklist). This is purely demonstrative; it does not modify system firewall rules.

## Metrics and how to interpret them 📈
- Accuracy — overall hit rate (can be misleading with highly imbalanced datasets; don't rely on it alone).
- Precision — of the items flagged as attack, how many were actually attacks (low precision -> many false alarms).
- Recall — of all actual attacks, how many were caught (low recall -> missed threats).
- F1-score — harmonic mean of precision and recall; balances both.
- False Positive Rate (FPR) — percent of normal samples incorrectly flagged as attack.
- Latency — average time taken for the detector to output a prediction.

Trade-offs to note:
- If you try to maximize recall (catch all attacks), you may increase false alarms (lower precision).
- Detection latency matters in real-time settings: a complex model may yield higher detection quality but higher latency.

## Tweaks & Tips for better results 🛠️
- Data and features: add more session-aware features (e.g., rate per cell, connection churn per IP, patterns across minute windows).
- Training: try XGBoost / LightGBM if you need better performance for tabular data.
- Hyperparameter tuning: run cross-validation and grid/random search to find better hyperparameters.
- Balancing/Resampling: you can balance the training dataset if attacks are sparse (SMOTE or similar), or use class weights.
- LSTM/sequence models: try the LSTM training script for sequence-based anomalies (use if temporal patterns matter).
- Explainability: SHAP helps identify which features contributed to the model's decision for a specific record.

## How to add your own data (real traffic) 💡
- Create a CSV with the columns expected by the generator outputs (timestamp, src_ip, packet_rate, bytes_sec, mean_pkt_size, protocol, cell_id, ue_id, num_connections, is_attack, attack_type) or adapt `utils.preprocess()` accordingly.
- Upload the CSV in the dashboard or run `python src/train_model.py` with your CSV to re-train models.

## Using Real Datasets (where to find them & how to use them) 🔎

If you want to test the prototype on real-world traffic, here's a practical guide with recommended datasets, data conversion steps, and usage with this project.

### Recommended public datasets
- CICDDoS2019 (Canadian Institute for Cybersecurity): contains labeled DDoS attack flows and normal traffic. Good for modern DDoS patterns.
- CIC-IDS 2017: general intrusion detection dataset that includes denial-of-service attacks (varying attack types and realistic background traffic).
- CAIDA DDoS Attack 2007 / Anonymized Internet Traces: packet-level DDoS traces (PCAP). Carefully use as it contains anonymized addresses.
- UNSW-NB15 and UGR'16: good for general network intrusion research (may contain fewer DDoS samples).
- MAWI/WIDE traces: backbone captures that may include DDoS and interesting traffic profiles (often packet-level, large-scale.)

You can find them by searching the dataset name + the organization. Many are available at their institutional websites or via academic repositories.

### Real (RAN) / O-RAN-specific telemetry
- Real O-RAN telemetry is less commonly available publicly for privacy/security reasons. If you have access to a test RAN or an operator lab, you can export traffic or flows from the E2/O1 interfaces or synthetic PCAPs from the RAN emulator.
- For a quick start, use the public DDoS datasets above and then map flows to the fields used by this prototype.

### Converting PCAPs/Flows to our format
Our pipeline expects CSV rows with these columns (like the generator output):

timestamp, src_ip, packet_rate, bytes_sec, mean_pkt_size, protocol, cell_id, ue_id, num_connections, is_attack, attack_type

If your dataset is PCAP or flow logs, you can convert using tools such as:
- Zeek (Bro) — `conn.log` offers per-connection metrics
- Tshark / tcpdump — extract packets and fields
- CICFlowMeter — extract NetFlow-like CSV flows with many fields

Example conversion approach (using Zeek):
1. Run Zeek over a capture.pcap file:

```bash
zeek -r capture.pcap
```

2. Zeek produces `conn.log` (tab-separated) with fields such as `ts`, `id.orig_h` (src IP), `proto`, `orig_bytes`, `resp_bytes`, `orig_pkts`, `resp_pkts`, etc.
3. Aggregate Zeek connections into an interval-based summary per source IP (e.g., 1s or 5s windows) using a Python script. For each window and source IP, compute:
   - `packet_rate` = (orig_pkts + resp_pkts) / window_duration
   - `bytes_sec` = (orig_bytes + resp_bytes) / window_duration
   - `mean_pkt_size` = bytes / packets
   - `protocol` = 6 for TCP, 17 for UDP (use first observed protocol in the window)
   - `cell_id`, `ue_id` = if RAN/GTP fields are present; else set to 0 or derive from metadata
   - `num_connections` = number of unique destination endpoints seen by this source IP in the window
   - `is_attack` = if your dataset contains labels or if the time-window is known to contain attacks; else set to 0/unknown and use unsupervised detection
   - `attack_type` = if your dataset provides labels (e.g., `syn_flood`, `udp_flood`), set accordingly

Example `zeek_to_shieldoran.py` pseudo code snippet:
```python
import pandas as pd

# Load Zeek conn.log into a pandas DataFrame
df = pd.read_csv('conn.log', sep='\t', comment='#')

# Convert timestamp to integer seconds and group by (src IP, window_start)
df['window'] = (df['ts'] // 1).astype(int)  # for 1-second windows
group = df.groupby(['id.orig_h', 'window'])

records = []
for (src, w), grp in group:
  orig_pkts = grp['orig_pkts'].fillna(0).sum()
  resp_pkts = grp['resp_pkts'].fillna(0).sum()
  packet_rate = (orig_pkts + resp_pkts) / 1.0
  bytes_total = grp['orig_bytes'].fillna(0).sum() + grp['resp_bytes'].fillna(0).sum()
  bytes_sec = bytes_total / 1.0
  mean_pkt = (bytes_total / (orig_pkts + resp_pkts)) if (orig_pkts + resp_pkts) > 0 else 0
  proto = grp['proto'].mode().iloc[0] if len(grp['proto']) > 0 else 0
  rec = {
    'timestamp': w,
    'src_ip': src,
    'packet_rate': packet_rate,
    'bytes_sec': bytes_sec,
    'mean_pkt_size': mean_pkt,
    'protocol': 6 if proto == 'tcp' else 17 if proto == 'udp' else 0,
    'cell_id': 0,
    'ue_id': 0,
    'num_connections': grp['id.resp_h'].nunique(),
    'is_attack': 0,
    'attack_type': 'unknown'
  }
  records.append(rec)

pd.DataFrame(records).to_csv('data/traffic_from_pcap.csv', index=False)
```

If your dataset already provides NetFlow/CSV flows (e.g., CICFlowMeter output), you can directly transform fields to the above structure (packet counts, bytes, partition per timestamp/interval).

### Labeling and supervised training
- If the dataset includes per-flow labels (e.g., attack vs normal), you can use those to set `is_attack` and `attack_type`; otherwise, use unsupervised isolation forest or consider labeling based on attack timestamps.
- Many datasets (CIC, CAIDA on certain captures) include labeled attack intervals; you may need to align windows with label timestamps.

### Running the model & dashboard using real data
1. Place the converted CSV in `data/` or any path you choose.
2. Train the models on `data/your_real_traffic.csv`:
```bash
python src/train_model.py --input data/your_real_traffic.csv --output models/
```
3. Evaluate & Generate ROC:
```bash
python src/evaluate.py --input data/your_real_traffic.csv --rf models/rf_model.joblib --iso models/iso_model.joblib --best models/best_model.joblib
```
4. Run the dashboard and either upload the CSV or use the `Data source -> Load CSV` option and upload your converted CSV.

### If you don't have labels
- Train an `IsolationForest` using `src/train_model.py` (it will fit on normal traffic if you pass a mostly normal dataset and use it unsupervised), or
- Build a weak-supervised label by setting `is_attack` to 1 for flows during known attack timestamps and train RF with that label.

### Privacy & Legal concerns
- Publicly available datasets are usually anonymized and cleared for research, but check dataset licenses and terms before using them.
- Never attempt to collect traffic from networks you don't own or have authorization to test. Real user data contains PII and carries legal obligations.

### Final recommendations
- Start with a public labeled dataset like `CICDDoS2019` for DDoS-specific testing and `Zeek`/`CICFlowMeter` to generate flow-level CSVs.
- Tune aggregation window size (1s or 5s) to match the timescale of attacks (SYN flood may require sub-second windows, volumetric attacks may be multi-second windows).
- Evaluate per-attack-type results and adjust the model or features accordingly.

An optional conversion script `scripts/convert_pcap_to_csv.py` can be added with Zeek or tshark instructions and a basic mapping to the fields this demo expects.
To request this script, open an issue or submit a pull request proposing the conversion code and mapping.

## What exactly is being trained and how (Plain-language walkthrough)

If you're unsure what this project actually trains and why, here’s a plain-language explanation of the steps you just performed or will perform when running the demo.

1) The data (rows) — what each line means
- Each row in `data/traffic.csv` is a short time snapshot for a single source IP (e.g., what happened for IP X between time T and T+1s).
- Fields like `packet_rate` and `bytes_sec` describe how busy that IP was in that snapshot. `num_connections` is the number of distinct IPs/ports that same IP contacted in the period.
- `is_attack` is a label (0 = normal, 1 = attack) if you are using synthetic or labeled real data; otherwise leave it blank and use unsupervised approaches.

2) The features — what the model actually sees
- The pipeline transforms raw fields into numeric features that machine learning models can use. For example:
  - `packet_rate` (packets per second) — high values can indicate volumetric attacks.
  - `bytes_sec` — how many bytes were transferred per second.
  - `mean_pkt_size` — average packet size; small packets + high rate is a sign of some DDoS types.
  - `is_tcp` (derived) — whether the protocol is TCP; different attacks use different protocols.
  - `bytes_per_packet` (derived) — a ratio, often lighter-weight attacks change this metric.

3) The models you train — what they learn
- RandomForest (supervised): if you have labeled data, this model learns patterns that were labeled as `is_attack=1`. It’s straightforward and good for tabular features.
- IsolationForest (unsupervised): if you don’t have labels, this model learns the “shape” of normal behavior and flags unusual rows by how isolated they are from normal.
- LSTM (optional): if your detection needs to see time sequences (e.g., patterns spaced over a few seconds), LSTMs learn temporal correlations.

4) The training workflow — what the commands do
- Generate data: `python src/traffic_generator.py --n_samples 5000 --attack_ratio 0.12` creates synthetic snapshots with both normal and attack rows.
- Train: `python src/train_model.py --input data/traffic.csv --output models/` will train RandomForest & IsolationForest and save them to `models/`.
- Evaluate: `python src/evaluate.py` computes ROC curves, AUCs, and saves `models/roc.png`. This helps you compare model quality.
- Inspect: `python src/infer_demo.py --csv data/traffic.csv` runs inference using saved models and prints detection stats.

5) What the models are learning in plain words
- The RandomForest learns to map combinations of input features to the `is_attack` label: it’s learning rules like “if packet_rate is above X and number of connections is above Y then this is probably an attack.”
- The IsolationForest learns what normal data looks like and assigns high anomaly scores to anything that deviates a lot (useful for novel attacks).

6) Metrics — how to tell if the model is any good
- Precision = Of the times the model predicted attack, how many predictions were correct. High precision means fewer false alarms.
- Recall = Of the actual attack rows, how many the model detected. High recall means fewer missed attacks.
- F1 = Balance between precision and recall.
- FPR (False Positive Rate) = The fraction of normal traffic misclassified as attack — lower is better to avoid unnecessary mitigation.
- Latency = Time it takes the model to make a decision (important for real-time systems).

7) If you are clueless — simple next steps to try and learn
- Run the generator to create a small dataset, open `data/traffic.csv`, and examine a few rows: this helps build intuition.
  ```bash
  python src/traffic_generator.py --n_samples 100 --attack_ratio 0.12
  head -n 10 data/traffic.csv
  ```
- Train a model on this small dataset: see the printed evaluation metrics.
  ```bash
  python src/train_model.py --input data/traffic.csv --output models/
  ```
- Visualize the model decisions in the Streamlit dashboard:
  ```bash
  streamlit run src/app.py
  ```

8) How to improve from here
- If the model has too many false positives, improve precision by adding more features (rolling averages, per-cell aggregates) or tuning class weights.
- If the model misses attacks (low recall), ensure the training set contains enough attack examples or try ensemble approaches.
- If you need temporal detection, try the LSTM pipeline for windowed sequences.

A demonstration example is available on request: the repository can show a single example row, explain why the model flagged it (via SHAP), and show how changing features alters the label.

## Troubleshooting & common errors ⚠️
- Streamlit duplicate button ID error: Make sure widgets use unique `key` values (the current app assigns keys properly). If you add new controls, pass `key` to the widget.
- Deprecations: Streamlit 'use_container_width' is deprecated; `width='stretch'` has been used.
- Failing venv creation: ensure `python3-venv` is installed on Linux systems: `sudo apt install python3-venv`.
- Missing libraries (pandas, numpy, scikit-learn, etc.): install via `pip install -r requirements.txt` from the workspace.

### Representation & provenance (important note)
- This repository contains code and documentation for a prototype system. It is important to represent the origin and authorship of code and documentation accurately. If edits were performed by collaborators or automated tools, adjust `README.md` and `CONTRIBUTING.md` to describe collaboration and the roles involved as appropriate.
- If you are the repository owner and choose to claim authorship or contribute edits, make sure you comply with any institutional or licensing policies that apply to your project.

## Next steps and recommended reading 📚
- If you want to continue experimenting, try:
  - Adding more attack types (SYN flood with realistic timing, ICMP flood) to `traffic_generator.py`.
  - Adding time-window features (rolling averages) to `utils.preprocess()`.
  - Adding a UI page for model comparison and SHAP visualizations.
- References:
  - RandomForest tutorial: scikit-learn documentation.
  - Isolation Forest (unsupervised): scikit-learn docs and anomalous detection blogs.
  - SHAP explainability: shap docs & tutorials.

---
Available enhancement options:
1. Add a step-by-step guide for productionizing model updates (CI workflow that re-trains models).
2. Add additional attack patterns and evaluate detection performance by attack type.
3. Add an "Explainability" tab in the dashboard showing detailed SHAP visualizations for flagged records.

To request any of the above enhancements, open a GitHub issue or submit a pull request with changes. 
