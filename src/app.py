"""
Streamlit dashboard for real-time DDoS detection demo.
"""
import time
from collections import deque
from datetime import datetime

import pandas as pd
import streamlit as st
import plotly.express as px

from traffic_generator import generate_dataset
from detector import StreamingDetector
from utils import preprocess


@st.cache_data
def load_model_paths():
    try:
        from pathlib import Path
        import joblib
        rf = 'models/rf_model.joblib' if Path('models/rf_model.joblib').exists() else None
        iso = 'models/iso_model.joblib' if Path('models/iso_model.joblib').exists() else None
        best = 'models/best_model.joblib' if Path('models/best_model.joblib').exists() else None
        return rf, iso, best
    except Exception:
        return None, None


def record_to_row(rec, res, blocked):
    r = rec.copy()
    r['is_attack_pred'] = res['is_attack']
    r['latency'] = res.get('latency')
    r['blocked'] = blocked
    r['detected_by_rf'] = res.get('rf')
    r['detected_by_iso'] = res.get('iso')
    return r


def run_dashboard():
    st.title('ShieldORAN – Real-time DDoS Detection Demo')
    rf_path, iso_path, best_path = load_model_paths()
    if not rf_path or not iso_path:
        st.warning('Models not found. Please train models with `python src/train_model.py` first.')

        # Display model availability and which model is used as 'best'
        if rf_path:
            st.sidebar.write(f'RandomForest: {rf_path}')
        if iso_path:
            st.sidebar.write(f'IsolationForest: {iso_path}')
        if best_path:
            st.sidebar.write(f'Best model: {best_path}')
    detector = StreamingDetector(rf_model_path=rf_path, iso_model_path=iso_path, best_model_path=best_path)
    st.sidebar.header('Settings')
    throttle = st.sidebar.slider('Simulated throttle (seconds per record)', 0.0, 1.0, 0.05)
    mitigation_enabled = st.sidebar.checkbox('Enable mitigation (blocking)', value=True)
    stream_size = st.sidebar.number_input('Stream window size', min_value=50, max_value=5000, value=200)

    # If there's a data file, we stream it. Otherwise we generate
    source_choice = st.sidebar.radio('Traffic source', ['Generate dataset', 'Load CSV'])
    csv_file = None
    if source_choice == 'Generate dataset':
        generate_demo = st.sidebar.button('Generate demo dataset (1k)', key='gen_demo')
        if generate_demo:
            generate_dataset(n_samples=1000, attack_ratio=0.1, output_path='data/traffic.csv')
            st.sidebar.success('Generated data/traffic.csv')
    else:
        csv_file = st.sidebar.file_uploader('Upload CSV', type=['csv'])

    if csv_file:
        df_src = pd.read_csv(csv_file)
        def gen():
            for _, r in df_src.iterrows():
                yield r.to_dict()
    else:
        # Create an on-the-fly generator that uses the same data
        def gen():
            import itertools
            # Use the dataset if exists
            try:
                df = pd.read_csv('data/traffic.csv')
            except Exception:
                # If not, generate one in memory
                from traffic_generator import generate_dataset
                df = None
                generate_dataset(n_samples=1000, attack_ratio=0.1, output_path='data/traffic.csv')
                df = pd.read_csv('data/traffic.csv')
            for _, r in df.iterrows():
                yield r.to_dict()

    # UI placeholders
    cols = st.columns(2)
    chart_place = cols[0].empty()
    table_place = cols[1].empty()
    blocklist_place = st.sidebar.empty()
    # Provide a single clear block list action (outside the streaming loop) to avoid duplicate widget IDs
    if st.sidebar.button('Clear block list', key='clear_block_list'):
        detector.blocked.clear()
        blocklist_place.success('Cleared blocklist')
    shap_place = st.sidebar.empty()

    # Stats
    stats = st.empty()
    # Last events
    last_events = deque(maxlen=stream_size)

    stream = gen()
    st.header('Stream')
    run_button = st.button('Start stream', key='start_stream')
    stop_button = st.button('Stop stream', key='stop_stream')
    if 'running' not in st.session_state:
        st.session_state['running'] = False
    if run_button:
        st.session_state['running'] = True
    if stop_button:
        st.session_state['running'] = False
    while st.session_state.get('running', False):
        try:
            rec = next(stream)
        except StopIteration:
            st.info('Stream ended')
            break
        res = detector.predict_single(rec)
        if mitigation_enabled and res['is_attack']:
            detector.block_ip(res['src_ip'])
        row = record_to_row(rec, res, detector.is_blocked(res['src_ip']))
        last_events.append(row)
        # Plot
        df_plot = pd.DataFrame(list(last_events))
        try:
            fig = px.line(df_plot, x='timestamp', y='packet_rate', color='is_attack_pred', title='Packet rate')
            chart_place.plotly_chart(fig, width='stretch')
        except Exception:
            chart_place.write(df_plot.head())

        table_place.dataframe(df_plot.tail(20))
        # Show blocklist
        bl = list(detector.blocked)
        if len(bl) > 0:
            blocklist_place.write(f"Blocked IPs ({len(bl)})")
            blocklist_place.write('\n'.join(bl[:50]))
        # Stats
        n_detected = df_plot['is_attack_pred'].sum()
        n_total = len(df_plot)
        stats.metric('Events', n_total)
        stats.metric('Detections', n_detected)
        avg_latency = df_plot['latency'].mean() * 1000 if 'latency' in df_plot.columns and len(df_plot) > 0 else None
        if avg_latency is not None:
            stats.metric('Avg latency (ms)', f"{avg_latency:.2f}")
        # Try SHAP explainability for recent flagged events if RF model exists and shap installed
        try:
            if rf_path and len(df_plot) > 0:
                import joblib
                import shap
                rf = joblib.load(rf_path)
                # use the last 100 events to compute background
                X_window, _ = preprocess(pd.DataFrame(list(last_events)))
                if len(X_window) > 0:
                    background = X_window.sample(n=min(100, len(X_window)), random_state=42)
                    explainer = shap.TreeExplainer(rf, data=background)
                    # compute shap for latest row
                    latest_X = X_window.tail(1)
                    shap_values = explainer.shap_values(latest_X)
                    # Render a compact bar of most important features
                    fig = shap.plots.bar(shap_values, show=False) if hasattr(shap.plots, 'bar') else None
                    shap_html = shap.plots._waterfall.waterfall_legacy(explainer.expected_value[1], shap_values[1][0], latest_X.iloc[0]) if False else None
                    # fallback: write textual summary
                    shap_summary = shap_values
                    shap_place.write('SHAP explanation available (see logs)')
        except Exception:
            # if shap or joblib not available, skip silently
            pass
        time.sleep(throttle)
        # stop handling
        if st.session_state.get('running') is False:
            break


if __name__ == '__main__':
    run_dashboard()
