import pandas as pd
import requests
import time
import random

print("🚀 Menjalankan Blibli IoT Truck Telemetry Simulator...")
print("📡 Menghubungkan ke Enterprise Event Bus (localhost:5000)...")

# Baca data historis
df = pd.read_csv('live_telemetry_blibli.csv.csv')

while True:
    try:
        # Ambil 1 baris acak sebagai simulasi 1 truk
        sample = df.sample(1)
        
        # Buat payload (paket data)
        payload = {
            "jarak_km": int(sample['jarak_km'].values[0]),
            "cuaca_buruk": int(sample['cuaca_buruk'].values[0]),
            "macet": int(sample['macet'].values[0])
        }
        
        # Tembak data ke jalur khusus Ingestion API di server AI kita
        response = requests.post('http://localhost:5000/api/ingest', json=payload)
        
        if response.status_code == 200:
            print(f"✅ Data GPS Terkirim -> Jarak: {payload['jarak_km']}km | Cuaca: {payload['cuaca_buruk']} | Macet: {payload['macet']}")
            
        # Jeda acak 2-4 detik biar kelihatan natural (tidak seperti bot)
        time.sleep(random.uniform(2, 4))
        
    except requests.exceptions.ConnectionError:
        print("❌ Gagal terhubung ke Server. Pastikan ai_server.py sudah menyala!")
        time.sleep(5)