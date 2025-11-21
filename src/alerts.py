# src/alerts.py
from datetime import datetime
import pandas as pd
from predict import predict_all, load_data

# umbrales configurables
THRESHOLDS = {
    'temp_crit': 29.0,
    'temp_warn': 27.5,
    'hum_low': 40.0,
    'hum_high': 70.0,
    'energia_high': 5.0
}

def evaluate():
    df = load_data()
    preds = predict_all()
    alerts = []
    now = datetime.now().isoformat(sep=' ')
    # revisar predicciones y estado actual
    for piso in [1,2,3]:
        cur = df[df['piso']==piso].sort_values('timestamp').tail(1)
        if cur.empty:
            continue
        cur_temp = float(cur['temp_C'].iloc[-1])
        cur_hum = float(cur['humedad_pct'].iloc[-1])
        cur_kw = float(cur['energia_kW'].iloc[-1])
        ptemp = preds[f'piso_{piso}']['temp_pred_+60']
        phum = preds[f'piso_{piso}']['hum_pred_+60']

        # checks
        # 1) Predicción temp crítica
        if ptemp is not None and ptemp >= THRESHOLDS['temp_crit']:
            alerts.append({
                'timestamp': now,
                'piso': piso,
                'variable': 'temperatura (predicción)',
                'nivel': 'Crítica',
                'recomendacion': f'Ajustar setpoint del Piso {piso} a 24 °C en los próximos 15 min.'
            })
        elif ptemp is not None and ptemp >= THRESHOLDS['temp_warn']:
            alerts.append({
                'timestamp': now,
                'piso': piso,
                'variable': 'temperatura (predicción)',
                'nivel': 'Media',
                'recomendacion': f'Revisar ventilación y carga térmica del Piso {piso}.'
            })
        # 2) Actual temp + alta energia -> riesgo combinado
        if cur_temp >= THRESHOLDS['temp_warn'] and cur_kw >= THRESHOLDS['energia_high']:
            alerts.append({
                'timestamp': now,
                'piso': piso,
                'variable': 'riesgo combinado',
                'nivel': 'Crítica',
                'recomendacion': f'Redistribuir carga eléctrica del Piso {piso} al 1 en la próxima hora.'
            })
        # 3) Humedad fuera de rango
        if phum is not None and (phum <= THRESHOLDS['hum_low'] or phum >= THRESHOLDS['hum_high']):
            alerts.append({
                'timestamp': now,
                'piso': piso,
                'variable': 'humedad (predicción)',
                'nivel': 'Media',
                'recomendacion': f'Incrementar ventilación del Piso {piso}; revisar puertas/celosías.'
            })
    return alerts

if __name__ == "__main__":
    import json
    a = evaluate()
    print(json.dumps(a, indent=2))
