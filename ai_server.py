from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO
import sqlite3
from datetime import datetime
import joblib
import random

app = Flask(__name__)
CORS(app)
# Inisialisasi WebSocket Engine untuk komunikasi bidirectional real-time
socketio = SocketIO(app, cors_allowed_origins="*")

DB_NAME = 'blibli_logistics.db'

# Memuat model XGBoost yang sudah matang dari Model Registry (Inference Only)
try:
    model = joblib.load('xgboost_model_v1.pkl')
except FileNotFoundError:
    print("❌ ERROR: File 'xgboost_model_v1.pkl' tidak ditemukan!")
    print("💡 SILAKAN JALANKAN 'python train_model.py' TERLEBIH DAHULU UNTUK MEMBUAT MODEL.")

# --- 1. INISIALISASI DATABASE SQL ---
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS delivery_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            truck_id TEXT,
            status TEXT,
            jarak_km INTEGER,
            probabilitas_telat REAL,
            emisi_co2 REAL,
            cuaca_buruk INTEGER,
            macet INTEGER
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- 2. THE EVENT BUS / INGESTION API (Menerima data dari iot_simulator.py) ---
@app.route('/api/ingest', methods=['POST'])
def ingest_telemetry():
    data = request.json
    jarak = data['jarak_km']
    cuaca = data['cuaca_buruk']
    macet = data['macet']
    
    # Simulasi koordinat acak GPS di sekitar Jakarta-Bekasi
    lat = -6.2500 + random.uniform(-0.08, 0.08)
    lng = 106.9000 + random.uniform(-0.08, 0.08)
    truck_id = f"TRK-{(jarak * 73) % 9000 + 1000}"

    # Eksekusi Prediksi Asli XGBoost (Inference Sub-Millisecond)
    probabilitas_telat = model.predict_proba([[jarak, cuaca, macet]])[0][1]
    
    # Kalkulasi Matematika GLEC v3 & Waktu SLA
    base_emission = jarak * 2 * 0.16
    eta_normal = int((jarak / 40) * 60)
    
    kondisi_cuaca = "Badai/Hujan 🌧️" if cuaca >= 1 else "Cerah ☀️"
    kondisi_jalan = "Macet Total 🚗" if macet >= 1 else "Lancar 🛣️"
    
    if probabilitas_telat > 0.20 or cuaca >= 1 or macet >= 1:
        status = "DANGER"
        emisi_final = round(base_emission * 1.20, 2) # Penalti Idle Engine +20%
        waktu_tambahan = max(15, int(eta_normal * 0.5))
        
        response_data = {
            "status": status, "truck_id": truck_id, "lat": lat, "lng": lng,
            "sla_info": f"Risiko Keterlambatan: {round(probabilitas_telat*100, 1)}% | Sisa Jarak: {jarak} km",
            "prediksi_detail": f"Akar Masalah: {kondisi_cuaca} & {kondisi_jalan}. ETA normal ({eta_normal} mnt) diprediksi mundur menjadi {eta_normal + waktu_tambahan} mnt.",
            "cctv_info": f"{4 + (jarak % 6)} Truk, {(4 + (jarak % 6))*2 + (jarak % 3)} Orang (Area Antre)", "kepadatan": "Tinggi",
            "glec_rute": "Kalkulasi Jalur Alternatif (Diverted)", "glec_waktu": f"Delay +{waktu_tambahan} Menit",
            "glec_emisi": f"{emisi_final} kg CO2e (Kena Penalti Idle)",
            "ai_action": "Otorisasi Reroute Otomatis via Tol Terdekat. Butuh Otorisasi Manual Dispatcher."
        }
    else:
        status = "SAFE"
        emisi_final = round(base_emission, 2)
        
        response_data = {
            "status": status, "truck_id": truck_id, "lat": lat, "lng": lng,
            "sla_info": f"Risiko Keterlambatan: {round(probabilitas_telat*100, 1)}% | Sisa Jarak: {jarak} km",
            "prediksi_detail": f"Kondisi Lapangan: {kondisi_cuaca} & {kondisi_jalan}. ETA aman sesuai target: {eta_normal} menit.",
            "cctv_info": f"{(jarak % 4)} Truk, {(jarak % 4)*2 + (jarak % 2)} Orang (Area Lancar)", "kepadatan": "Rendah",
            "glec_rute": "Jalur Tol Utama Sesuai Konfigurasi Awal", "glec_waktu": "On Track",
            "glec_emisi": f"{emisi_final} kg CO2e (Optimal)",
            "ai_action": "Parameter rute dalam batas aman. Monitoring dilanjutkan."
        }

    # PERSISTENSI DATA: Simpan Log ke SQLite secara Otomatis
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO delivery_logs (timestamp, truck_id, status, jarak_km, probabilitas_telat, emisi_co2, cuaca_buruk, macet)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), truck_id, status, jarak, float(probabilitas_telat), emisi_final, cuaca, macet))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database Error: {e}")

    # SERVER PUSH: Mengirimkan data telemetri langsung ke frontend via WebSocket secara Asynchronous
    socketio.emit('live_truck_event', response_data)
    
    return jsonify({"message": "Telemetry Data Ingested and Streamed"}), 200

# --- 3. EXECUTIVE KPI ENDPOINT (DNYAMIC SQL AGGREGATION UNTUK CHART.JS) ---
@app.route('/api/kpi')
def get_kpi():
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Hitung data riil gabungan baseline perusahaan + data live dari SQLite
        cursor.execute("SELECT COUNT(*) FROM delivery_logs")
        total_fleet = 12450 + cursor.fetchone()[0] 
        
        cursor.execute("SELECT COUNT(*) FROM delivery_logs WHERE status='DANGER'")
        ai_interventions = 342 + cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(emisi_co2) FROM delivery_logs WHERE status='DANGER'")
        db_carbon = cursor.fetchone()[0] or 0
        carbon_saved_kg = round(1845.5 + (db_carbon * 0.15), 1) 
        
        cursor.execute("SELECT COUNT(*) FROM delivery_logs WHERE macet=1 AND cuaca_buruk=0")
        r_macet = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM delivery_logs WHERE cuaca_buruk=1")
        r_cuaca = cursor.fetchone()[0]
        
        base_macet = 45 + r_macet
        base_cuaca = 35 + r_cuaca
        
        conn.close()
        
        return jsonify({
            "kpi_summary": {
                "total_fleet": total_fleet,
                "ai_interventions": ai_interventions,
                "carbon_saved_kg": carbon_saved_kg,
                "sla_compliance": 94.8
            },
            "chart_carbon": {
                "labels": ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"],
                "standard_co2": [520, 540, 490, 510, 480, 550, 530],
                "ai_optimized_co2": [410, 430, 390, 400, 370, 440, 420]
            },
            "chart_risk_factors": {
                "labels": ["Macet Total (CCTV)", "Badai/Hujan", "Kendala Mesin", "Lainnya"],
                "data": [base_macet, base_cuaca, 15, 5]
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Menggunakan Eventlet/Gevent web server bawaan socketio untuk performa tinggi
    socketio.run(app, port=5000, debug=True)