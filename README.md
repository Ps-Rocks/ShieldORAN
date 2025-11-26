# Real-Time DDoS Detection System for O-RAN Networks

This repository contains a prototype: an AI-powered intrusion detection system to identify and mitigate DDoS attacks for O-RAN-like networks.

Components:
- Traffic Simulator: `src/traffic_generator.py` — synthetic O-RAN traffic (normal + attack patterns)
- ML Detection Engine: `src/train_model.py`, `src/detector.py` — training, evaluating, and loading models
- Response Dashboard: `src/app.py` — Streamlit app to visualize traffic and control mitigation actions

Features:
- RandomForest and IsolationForest implementations for anomaly detection
- Real-time classification and simulated mitigation
- Metrics collection (latency, false-positive rate)
- SHAP explainability for model decisions

Requirements:
- Python 3.10+
- See `requirements.txt`

Quickstart:

Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Generate data and train model:

```bash
python src/traffic_generator.py --output data/traffic.csv --n_samples 50000
python src/train_model.py --input data/traffic.csv --output models/rf_model.joblib
```

Start the Streamlit dashboard:

```bash
streamlit run src/app.py
```

Project structure:

- `src/` – main Python modules
- `data/` – generated data (created when you run generator)
- `models/` – saved models and metadata

License & Notes:
- This is a prototype and educational example only. It's not production ready.
- The attack patterns are simulated for research/demo purposes.

To run the generator, train models, and start the dashboard in this environment, use the commands below.
See the user guide for a tech-friendly explanation of how this demo works and how to run it:
- `docs/USAGE.md` — A user-friendly guide and step-by-step usage instructions.
## Details & Tips
- The `src/traffic_generator.py` creates a synthetic O-RAN-like dataset with normal vs DDoS attack labels.
- `src/train_model.py` trains a RandomForest classifier and an IsolationForest; the RandomForest is supervised while IsolationForest is unsupervised (fits on normal traffic only).
- `src/app.py` is a Streamlit dashboard that streams traffic records, runs detection, and simulates mitigation by blocking offending IPs.
### Expected Outcomes
- The prototype is intended as a research demo: dataset and results depend on parameters chosen. Expect a reasonable accuracy (~80-95%) depending on the features and training size.
- For production-grade results, you will need real O-RAN data, feature engineering, and extensive model hyperparameter tuning.

### Extending the prototype
- Add additional attack patterns to `traffic_generator.py` (SYN flood, ICMP flood, UDP flood with different profiles)
- Replace RandomForest with more sophisticated architectures (XGBoost, LightGBM) or a time-series LSTM and compare metrics.
- Integrate real O-RAN monitoring tools or packet capture (PCAP) parsing for realistic inputs.

### Example commands
```bash
python src/traffic_generator.py --n_samples 5000 --attack_ratio 0.12
python src/train_model.py --input data/traffic.csv --output models/
python src/infer_demo.py --csv data/traffic.csv
streamlit run src/app.py
```

### Run with Docker

Build and run the container locally:

```bash
docker build -t shieldoran-demo .
docker run -p 8501:8501 shieldoran-demo
```
## Testing

Run unit tests (ensure dependencies installed):

```bash
pip install pytest
pytest -q
```
