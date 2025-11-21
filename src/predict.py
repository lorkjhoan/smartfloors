# src/predict.py
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

# Detectar la ruta absoluta del CSV, sin depender del directorio de ejecución
BASE_DIR = Path(__file__).resolve().parents[1]  # sube un nivel desde /src/
CSV_PATH = BASE_DIR / 'data' / 'sim_data.csv'

def load_data():
    """Carga el archivo de datos simulados con conversión automática de fechas."""
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {CSV_PATH}")
    df = pd.read_csv(CSV_PATH)
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    df = df.dropna(subset=['timestamp'])
    return df

def rolling_predict(df, piso, column='temp_C', window=10):
    dfp = df[df['piso'] == piso].sort_values('timestamp').tail(window)
    if len(dfp) == 0:
        return None
    mean_val = dfp[column].mean()
    if len(dfp) >= 2:
        delta = (dfp[column].iloc[-1] - dfp[column].iloc[0]) / max(1, len(dfp)-1)
    else:
        delta = 0.0
    steps = 60
    prediction = mean_val + delta * steps
    return round(float(prediction), 2)

def predict_all():
    df = load_data()
    results = {}
    for piso in [1,2,3]:
        results[f'piso_{piso}'] = {
            'temp_pred_+60': rolling_predict(df, piso, 'temp_C', window=10),
            'hum_pred_+60': rolling_predict(df, piso, 'humedad_pct', window=10)
        }
    return results

if __name__ == "__main__":
    print("Usando archivo:", CSV_PATH)
    print(predict_all())
