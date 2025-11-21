# src/data_sim.py
import time
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import argparse
import os

CSV_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'sim_data.csv')

def generate_row(ts, piso):
    # Base values por piso (pueden ajustarse)
    base_temp = {1: 24.0, 2: 25.0, 3: 26.0}
    base_hum = {1: 50.0, 2: 55.0, 3: 60.0}
    base_kw = {1: 2.5, 2: 3.2, 3: 4.0}
    temp = base_temp[piso] + np.random.normal(0, 0.4)
    hum = base_hum[piso] + np.random.normal(0, 2.0)
    energia = max(0.1, base_kw[piso] + np.random.normal(0, 0.2))
    return {
        'timestamp': ts.strftime('%Y-%m-%d %H:%M:%S'),
        'edificio': 'A',
        'piso': piso,
        'temp_C': round(float(temp), 2),
        'humedad_pct': round(float(hum), 2),
        'energia_kW': round(float(energia), 3)
    }

def ensure_csv():
    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'data'), exist_ok=True)
    if not os.path.exists(CSV_PATH):
        df = pd.DataFrame(columns=['timestamp','edificio','piso','temp_C','humedad_pct','energia_kW'])
        df.to_csv(CSV_PATH, index=False)

def run(demo=False):
    ensure_csv()
    ts = datetime.now()
    # seed history: generar 180 registros por piso (~3 horas si demoran 1/min); aquí generamos 120 para inicio
    history = []
    for i in range(120):
        for piso in [1,2,3]:
            history.append(generate_row(ts - timedelta(minutes=120-i), piso))
    df_hist = pd.DataFrame(history)
    df_hist.to_csv(CSV_PATH, index=False)

    interval = 1 if demo else 60  # seconds: demo fast; else normal 60s (1/min)
    print(f"Simulación iniciada. demo={demo}. Escribiendo a {CSV_PATH} cada {interval}s")
    try:
        while True:
            ts = datetime.now()
            new_rows = []
            for piso in [1,2,3]:
                new_rows.append(generate_row(ts, piso))
            df = pd.read_csv(CSV_PATH)
            df = pd.concat([df, pd.DataFrame(new_rows)], ignore_index=True)
            # mantener solo últimas 6 horas (si quieren)
            # Convertir timestamps de forma flexible (acepta milisegundos)
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce', format='mixed')
            df = df.dropna(subset=['timestamp'])
            cutoff = datetime.now() - timedelta(hours=6)
            df = df[df['timestamp'] >= cutoff]
            df.to_csv(CSV_PATH, index=False, date_format='%Y-%m-%d %H:%M:%S')
            time.sleep(interval)
    except KeyboardInterrupt:
        print("Simulación detenida.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--demo', action='store_true', help='Modo demo: interval=1s')
    args = parser.parse_args()
    run(demo=args.demo)
