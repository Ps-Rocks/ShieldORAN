
#!/usr/bin/env bash
set -euo pipefail

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Generate data
python src/traffic_generator.py --n_samples 5000 --attack_ratio 0.12

# Train models
python src/train_model.py --input data/traffic.csv --output models/

# Optional: explain model
python src/explain_model.py --rf models/rf_model.joblib --data data/traffic.csv || true

# Optional: evaluate models and generate ROC
python src/evaluate.py --input data/traffic.csv --rf models/rf_model.joblib --iso models/iso_model.joblib --best models/best_model.joblib || true

# Run dashboard
streamlit run src/app.py
