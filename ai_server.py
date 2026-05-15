from flask import Flask, jsonify
import pandas as pd
import xgboost as xgb
import random

app = Flask(__name__)

# --- Inisialisasi Otak 1 (BACA DARI MOCKAROO!) ---
# AI sekarang belajar dari 1000 data simulasi yang kamu buat
df = pd.read_csv('live_telemetry_blibli.csv')
model = xgb.XGBClassifier(eval_metric='logloss').fit(df[['jarak_km', 'cuaca_buruk', 'macet']], df['terlambat'])

# --- Endpoint 1: Prediksi Delay ---
@app.route('/ai/predict-delay')
def predict_delay():
    # Mengambil 1 baris acak dari file CSV (Simulasi truk masuk)
    sample_data = df.sample(1)
    jarak = int(sample_data['jarak_km'].values[0])
    cuaca = int(sample_data['cuaca_buruk'].values[0])
    macet = int(sample_data['macet'].values[0])
    
    prediksi = model.predict(sample_data[['jarak_km', 'cuaca_buruk', 'macet']])
    
    if prediksi[0] == 1:
        status = "TERLAMBAT"
        pesan = f"Peringatan! Jarak {jarak}km terdeteksi badai/macet. Agen AI merekomendasikan rute alternatif!"
    else:
        status = "AMAN"
        pesan = f"Jarak tempuh {jarak}km. Cuaca & Lalin kondusif. SLA Pengiriman terjaga."

    return jsonify({"status": status, "pesan": pesan})

# --- Endpoint 2: Visi AI (CCTV) ---
@app.route('/ai/vision-analysis')
def vision_analysis():
    return jsonify({
        "objek_terdeteksi": "4 Orang, 1 Bus, 1 Stop Sign",
        "kepadatan": "Tinggi",
        "status_area": "Area Loading Sibuk"
    })

# --- Endpoint 3: Optimisasi Rute ---
@app.route('/ai/optimize-route')
def optimize_route():
    return jsonify({
        "rute": "Jalur Tol Utama",
        "emisi": "13.83 kg CO2e",
        "waktu": "60 Menit",
        "skor": "Optimal"
    })

if __name__ == '__main__':
    app.run(port=5000)